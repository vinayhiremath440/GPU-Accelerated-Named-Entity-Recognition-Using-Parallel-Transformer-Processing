# GPU-Accelerated Named Entity Recognition Using Parallel Transformer Processing

A PyTorch + CUDA implementation and benchmarking suite for **GPU-Accelerated Named Entity Recognition (NER)** using parallel Transformer processing, fused scaled dot-product attention, Automatic Mixed Precision (FP16), and length-sorted Smart Batching.

## Project Structure
- [`main.py`](file:///e:/Sem-5/pgc%20cp/main.py) — End-to-end training, evaluation, sample inference, and CPU vs. GPU benchmarking.
- [`src/model.py`](file:///e:/Sem-5/pgc%20cp/src/model.py) — `ParallelTransformerNER` (with `F.scaled_dot_product_attention` + TENER-style relative distance bias) and `BiLSTMNERBaseline`.
- [`src/data.py`](file:///e:/Sem-5/pgc%20cp/src/data.py) — CoNLL-style BIO NER dataset generator and `SmartBatchSampler` (length-sorted bucketing).
- [`src/train_eval.py`](file:///e:/Sem-5/pgc%20cp/src/train_eval.py) — GPU AMP (FP16) training loop, Precision/Recall/F1 evaluation, and inference.
- [`src/benchmark.py`](file:///e:/Sem-5/pgc%20cp/src/benchmark.py) — Throughput (tokens/sec, sentences/sec), latency, padding efficiency, and peak GPU memory benchmarks.
- [`PAPER_ANALYSIS.md`](file:///e:/Sem-5/pgc%20cp/PAPER_ANALYSIS.md) — Analysis of 3 related papers (TENER, PIQN, PaDeLLM-NER).

## How to Run
```powershell
pip install -r requirements.txt
python main.py
```

## Sample Output
![Terminal Output](screenshots/terminal_output.png)
