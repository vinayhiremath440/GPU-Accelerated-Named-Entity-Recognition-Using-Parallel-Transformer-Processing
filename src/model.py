import math
import torch
import torch.nn as nn
import torch.nn.functional as F


class ParallelSelfAttention(nn.Module):
    """
    Multi-head self-attention using PyTorch's fused scaled_dot_product_attention
    (FlashAttention / Memory-Efficient Attention on CUDA) with optional
    TENER-style relative distance bias.
    """

    def __init__(self, d_model: int, n_heads: int, dropout: float = 0.1, max_rel_dist: int = 64):
        super().__init__()
        assert d_model % n_heads == 0, "d_model must be divisible by n_heads"
        self.d_model = d_model
        self.n_heads = n_heads
        self.head_dim = d_model // n_heads
        self.dropout = dropout
        self.max_rel_dist = max_rel_dist

        self.qkv_proj = nn.Linear(d_model, 3 * d_model, bias=False)
        self.out_proj = nn.Linear(d_model, d_model)
        self.rel_bias = nn.Embedding(2 * max_rel_dist + 1, n_heads)

    def _compute_rel_bias(self, seq_len: int, device: torch.device, dtype: torch.dtype) -> torch.Tensor:
        pos = torch.arange(seq_len, device=device)
        rel_pos = (pos.unsqueeze(0) - pos.unsqueeze(1)).clamp(-self.max_rel_dist, self.max_rel_dist)
        rel_pos = rel_pos + self.max_rel_dist
        # Shape: (1, n_heads, seq_len, seq_len)
        bias = self.rel_bias(rel_pos).permute(2, 0, 1).unsqueeze(0).to(dtype)
        return bias

    def forward(self, x: torch.Tensor, attention_mask: torch.Tensor) -> torch.Tensor:
        bsz, seq_len, _ = x.shape
        qkv = self.qkv_proj(x).view(bsz, seq_len, 3, self.n_heads, self.head_dim)
        q, k, v = qkv.unbind(dim=2)
        # (bsz, n_heads, seq_len, head_dim)
        q = q.transpose(1, 2)
        k = k.transpose(1, 2)
        v = v.transpose(1, 2)

        # Combine padding mask with TENER-style relative distance bias
        rel_bias = self._compute_rel_bias(seq_len, x.device, q.dtype)
        pad_mask = attention_mask.unsqueeze(1).unsqueeze(2)  # (bsz, 1, 1, seq_len)
        attn_bias = rel_bias.masked_fill(~pad_mask, float("-inf"))

        out = F.scaled_dot_product_attention(
            q, k, v,
            attn_mask=attn_bias,
            dropout_p=self.dropout if self.training else 0.0,
            is_causal=False,
        )
        out = out.transpose(1, 2).contiguous().view(bsz, seq_len, self.d_model)
        return self.out_proj(out)


class ParallelTransformerBlock(nn.Module):
    def __init__(self, d_model: int, n_heads: int, d_ff: int, dropout: float = 0.1):
        super().__init__()
        self.norm1 = nn.LayerNorm(d_model)
        self.attn = ParallelSelfAttention(d_model, n_heads, dropout=dropout)
        self.norm2 = nn.LayerNorm(d_model)
        self.ffn = nn.Sequential(
            nn.Linear(d_model, d_ff),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(d_ff, d_model),
            nn.Dropout(dropout),
        )

    def forward(self, x: torch.Tensor, attention_mask: torch.Tensor) -> torch.Tensor:
        x = x + self.attn(self.norm1(x), attention_mask)
        x = x + self.ffn(self.norm2(x))
        return x


class ParallelTransformerNER(nn.Module):
    """
    GPU-Accelerated Parallel Transformer for Named Entity Recognition.
    Processes all tokens in a sequence simultaneously without recurrent steps.
    """

    def __init__(
        self,
        vocab_size: int,
        num_tags: int,
        d_model: int = 256,
        n_heads: int = 8,
        n_layers: int = 4,
        d_ff: int = 1024,
        max_len: int = 512,
        dropout: float = 0.1,
    ):
        super().__init__()
        self.token_emb = nn.Embedding(vocab_size, d_model, padding_idx=0)
        self.pos_emb = nn.Embedding(max_len, d_model)
        self.emb_drop = nn.Dropout(dropout)

        self.layers = nn.ModuleList([
            ParallelTransformerBlock(d_model, n_heads, d_ff, dropout)
            for _ in range(n_layers)
        ])
        self.norm = nn.LayerNorm(d_model)
        # Parallel token-level classification head (non-autoregressive)
        self.classifier = nn.Linear(d_model, num_tags)

    def forward(self, input_ids: torch.Tensor, attention_mask: torch.Tensor) -> torch.Tensor:
        bsz, seq_len = input_ids.shape
        positions = torch.arange(seq_len, device=input_ids.device).unsqueeze(0).expand(bsz, seq_len)
        x = self.emb_drop(self.token_emb(input_ids) + self.pos_emb(positions))

        for layer in self.layers:
            x = layer(x, attention_mask)

        x = self.norm(x)
        return self.classifier(x)


class BiLSTMNERBaseline(nn.Module):
    """Sequential BiLSTM baseline to contrast against parallel Transformer GPU throughput."""

    def __init__(self, vocab_size: int, num_tags: int, d_model: int = 256, n_layers: int = 2):
        super().__init__()
        self.emb = nn.Embedding(vocab_size, d_model, padding_idx=0)
        self.lstm = nn.LSTM(
            d_model,
            d_model // 2,
            num_layers=n_layers,
            batch_first=True,
            bidirectional=True,
        )
        self.classifier = nn.Linear(d_model, num_tags)

    def forward(self, input_ids: torch.Tensor, attention_mask: torch.Tensor) -> torch.Tensor:
        x = self.emb(input_ids)
        out, _ = self.lstm(x)
        return self.classifier(out)
