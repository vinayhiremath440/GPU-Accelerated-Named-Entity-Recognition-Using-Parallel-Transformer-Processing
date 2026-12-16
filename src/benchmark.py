import json
import os
import time
from typing import Dict, Any
import torch
from torch.utils.data import DataLoader

from src.data import NERDataset, SmartBatchSampler, collate_ner_batch
from src.model import ParallelTransformerNER, BiLSTMNERBaseline


@torch.no_grad()
def _benchmark_loader(
    model: torch.nn.Module,
    loader: DataLoader,
    device: torch.device,
    use_amp: bool,
    warmup_batches: int = 3,
) -> Dict[str, Any]:
    model = model.to(device).eval()
    amp_enabled = use_amp and device.type == "cuda"

    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats(device)

    # Warmup
    for i, (input_ids, _, attention_mask) in enumerate(loader):
        if i >= warmup_batches:
            break
        input_ids = input_ids.to(device, non_blocking=True)
        attention_mask = attention_mask.to(device, non_blocking=True)
        with torch.amp.autocast("cuda", enabled=amp_enabled):
            _ = model(input_ids, attention_mask)

    if device.type == "cuda":
        torch.cuda.synchronize()

    total_tokens = 0
    total_padded_tokens = 0
    total_sentences = 0
    num_batches = 0

    start = time.perf_counter()
    for input_ids, _, attention_mask in loader:
        total_sentences += input_ids.size(0)
        total_padded_tokens += input_ids.numel()
        total_tokens += int(attention_mask.sum().item())
        num_batches += 1

        input_ids = input_ids.to(device, non_blocking=True)
        attention_mask = attention_mask.to(device, non_blocking=True)
        with torch.amp.autocast("cuda", enabled=amp_enabled):
            _ = model(input_ids, attention_mask)

    if device.type == "cuda":
        torch.cuda.synchronize()
    elapsed = time.perf_counter() - start

    peak_mem_mb = (
        torch.cuda.max_memory_allocated(device) / (1024 ** 2)
        if device.type == "cuda"
        else 0.0
    )

    return {
        "elapsed_sec": round(elapsed, 4),
        "tokens_per_sec": round(total_tokens / elapsed, 1),
        "sentences_per_sec": round(total_sentences / elapsed, 1),
        "avg_latency_ms_per_batch": round((elapsed / max(num_batches, 1)) * 1000, 2),
        "padding_efficiency_pct": round((total_tokens / max(total_padded_tokens, 1)) * 100, 1),
        "peak_gpu_mem_mb": round(peak_mem_mb, 2),
    }


def run_benchmarks(
    dataset: NERDataset,
    vocab_size: int,
    num_tags: int,
    batch_size: int = 64,
    save_path: str = "results/benchmark_results.json",
) -> Dict[str, Any]:
    """Compare CPU vs GPU FP32 vs GPU FP16 AMP + Smart Batching vs BiLSTM."""
    std_loader = DataLoader(
        dataset, batch_size=batch_size, shuffle=False, collate_fn=collate_ner_batch
    )
    smart_sampler = SmartBatchSampler(dataset, batch_size=batch_size, shuffle=False)
    smart_loader = DataLoader(
        dataset, batch_sampler=smart_sampler, pin_memory=torch.cuda.is_available(),
        collate_fn=collate_ner_batch,
    )

    transformer = ParallelTransformerNER(vocab_size=vocab_size, num_tags=num_tags)
    bilstm = BiLSTMNERBaseline(vocab_size=vocab_size, num_tags=num_tags)

    results: Dict[str, Any] = {}
    results["BiLSTM_CPU"] = _benchmark_loader(bilstm, std_loader, torch.device("cpu"), use_amp=False)
    results["Transformer_CPU"] = _benchmark_loader(transformer, std_loader, torch.device("cpu"), use_amp=False)

    if torch.cuda.is_available():
        gpu = torch.device("cuda")
        results["BiLSTM_GPU_FP32"] = _benchmark_loader(bilstm, std_loader, gpu, use_amp=False)
        results["Transformer_GPU_FP32_StdBatch"] = _benchmark_loader(transformer, std_loader, gpu, use_amp=False)
        results["Transformer_GPU_FP16_SmartBatch"] = _benchmark_loader(transformer, smart_loader, gpu, use_amp=True)

    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    with open(save_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    return results
