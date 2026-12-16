import torch
from torch.utils.data import DataLoader

from src.data import (
    TAG_TO_ID,
    NERDataset,
    SmartBatchSampler,
    build_vocab,
    collate_ner_batch,
    generate_ner_corpus,
)
from src.model import ParallelTransformerNER
from src.train_eval import evaluate_model, predict_sentence, train_model
from src.benchmark import run_benchmarks


def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"=== GPU-Accelerated Parallel Transformer NER ===")
    print(f"Device: {device}" + (f" ({torch.cuda.get_device_name(0)})" if device.type == "cuda" else ""))

    # 1. Dataset & Smart Batching
    corpus = generate_ner_corpus(num_samples=2500, seed=42)
    split = int(0.8 * len(corpus))
    train_corpus, test_corpus = corpus[:split], corpus[split:]

    vocab = build_vocab(train_corpus)
    train_ds = NERDataset(train_corpus, vocab)
    test_ds = NERDataset(test_corpus, vocab)

    train_sampler = SmartBatchSampler(train_ds, batch_size=64, shuffle=True)
    train_loader = DataLoader(
        train_ds,
        batch_sampler=train_sampler,
        pin_memory=(device.type == "cuda"),
        collate_fn=collate_ner_batch,
    )
    test_loader = DataLoader(
        test_ds,
        batch_size=64,
        shuffle=False,
        pin_memory=(device.type == "cuda"),
        collate_fn=collate_ner_batch,
    )

    # 2. Train Parallel Transformer NER
    print("\n[1/3] Training Parallel Transformer NER (AMP FP16 + Smart Batching)...")
    model = ParallelTransformerNER(vocab_size=len(vocab), num_tags=len(TAG_TO_ID))
    model, train_time = train_model(model, train_loader, device, epochs=8, use_amp=True)
    print(f"Training completed in {train_time:.2f}s")

    # 3. Evaluate
    metrics = evaluate_model(model, test_loader, device, use_amp=True)
    print(
        f"Test Metrics -> Precision: {metrics['precision']:.4f} | "
        f"Recall: {metrics['recall']:.4f} | F1: {metrics['f1']:.4f}"
    )

    # 4. Sample Inference
    sample = ["Dr.", "Elena", "Rostova", "developed", "CUDA", "at", "NVIDIA", "Corporation", "in", "San", "Francisco"]
    preds = predict_sentence(model, sample, vocab, device)
    print("\n[2/3] Sample NER Prediction:")
    print("  " + " ".join(f"{tok}/{tag}" for tok, tag in preds))

    # 5. Benchmarks
    print("\n[3/3] Running CPU vs. GPU & Smart Batching Throughput Benchmarks...")
    bench_ds = NERDataset(generate_ner_corpus(num_samples=2000, seed=99), vocab)
    results = run_benchmarks(bench_ds, vocab_size=len(vocab), num_tags=len(TAG_TO_ID), batch_size=64)

    print("\nBenchmark Results:")
    header = f"{'Configuration':<35} | {'Tok/s':>10} | {'Sent/s':>8} | {'Lat(ms)':>8} | {'PadEff%':>7} | {'Mem(MB)':>8}"
    print(header)
    print("-" * len(header))
    for name, r in results.items():
        print(
            f"{name:<35} | {r['tokens_per_sec']:>10.1f} | {r['sentences_per_sec']:>8.1f} | "
            f"{r['avg_latency_ms_per_batch']:>8.2f} | {r['padding_efficiency_pct']:>7.1f} | {r['peak_gpu_mem_mb']:>8.2f}"
        )


if __name__ == "__main__":
    main()
