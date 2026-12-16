import time
from typing import Dict, Tuple, List
import torch
import torch.nn as nn
from torch.utils.data import DataLoader

from src.data import ID_TO_TAG


def compute_ner_metrics(
    preds: List[List[int]],
    golds: List[List[int]],
) -> Dict[str, float]:
    """Compute entity-level (non-O token) Precision, Recall, and F1."""
    tp = fp = fn = 0
    for pred_seq, gold_seq in zip(preds, golds):
        for p, g in zip(pred_seq, gold_seq):
            if g == 0 and p == 0:
                continue
            if p == g and g != 0:
                tp += 1
            else:
                if p != 0:
                    fp += 1
                if g != 0:
                    fn += 1

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    return {"precision": precision, "recall": recall, "f1": f1}


def train_model(
    model: nn.Module,
    train_loader: DataLoader,
    device: torch.device,
    epochs: int = 8,
    lr: float = 3e-4,
    use_amp: bool = True,
) -> Tuple[nn.Module, float]:
    """Train NER model on GPU with Automatic Mixed Precision (FP16)."""
    model.to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-2)
    criterion = nn.CrossEntropyLoss(ignore_index=-100)
    amp_enabled = use_amp and device.type == "cuda"
    scaler = torch.amp.GradScaler("cuda", enabled=amp_enabled)

    start_time = time.perf_counter()
    for epoch in range(1, epochs + 1):
        model.train()
        total_loss = 0.0
        for input_ids, labels, attention_mask in train_loader:
            input_ids = input_ids.to(device, non_blocking=True)
            labels = labels.to(device, non_blocking=True)
            attention_mask = attention_mask.to(device, non_blocking=True)

            optimizer.zero_grad(set_to_none=True)
            with torch.amp.autocast("cuda", enabled=amp_enabled):
                logits = model(input_ids, attention_mask)
                loss = criterion(logits.view(-1, logits.size(-1)), labels.view(-1))

            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            total_loss += loss.item()

        avg_loss = total_loss / max(len(train_loader), 1)
        print(f"  Epoch {epoch:02d}/{epochs:02d} | Loss: {avg_loss:.4f}")

    if device.type == "cuda":
        torch.cuda.synchronize()
    elapsed = time.perf_counter() - start_time
    return model, elapsed


@torch.no_grad()
def evaluate_model(
    model: nn.Module,
    test_loader: DataLoader,
    device: torch.device,
    use_amp: bool = True,
) -> Dict[str, float]:
    model.eval()
    amp_enabled = use_amp and device.type == "cuda"
    all_preds: List[List[int]] = []
    all_golds: List[List[int]] = []

    for input_ids, labels, attention_mask in test_loader:
        input_ids = input_ids.to(device, non_blocking=True)
        attention_mask = attention_mask.to(device, non_blocking=True)

        with torch.amp.autocast("cuda", enabled=amp_enabled):
            logits = model(input_ids, attention_mask)
        preds = logits.argmax(dim=-1).cpu().tolist()
        golds = labels.tolist()

        for p_seq, g_seq in zip(preds, golds):
            valid_p, valid_g = [], []
            for p, g in zip(p_seq, g_seq):
                if g != -100:
                    valid_p.append(p)
                    valid_g.append(g)
            all_preds.append(valid_p)
            all_golds.append(valid_g)

    return compute_ner_metrics(all_preds, all_golds)


@torch.no_grad()
def predict_sentence(
    model: nn.Module,
    tokens: List[str],
    vocab: Dict[str, int],
    device: torch.device,
) -> List[Tuple[str, str]]:
    model.eval()
    ids = [vocab.get(t, vocab["<UNK>"]) for t in tokens]
    input_ids = torch.tensor([ids], dtype=torch.long, device=device)
    attention_mask = torch.ones_like(input_ids, dtype=torch.bool)
    logits = model(input_ids, attention_mask)
    pred_ids = logits.argmax(dim=-1).squeeze(0).cpu().tolist()
    return [(tok, ID_TO_TAG[pid]) for tok, pid in zip(tokens, pred_ids)]
