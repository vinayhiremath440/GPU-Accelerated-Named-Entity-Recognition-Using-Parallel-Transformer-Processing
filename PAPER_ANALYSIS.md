# Literature Analysis: GPU-Accelerated & Parallel Transformer NER

This document analyzes three key research papers related to **"GPU-Accelerated Named Entity Recognition Using Parallel Transformer Processing"** and maps their architectural insights to our PyTorch CUDA implementation.

---

## 1. TENER: Adapting Transformer Encoder for Named Entity Recognition
- **Authors:** Hang Yan, Bocao Deng, Xiaonan Li, Xipeng Qiu (Fudan University)
- **Reference:** [arXiv:1911.04474](https://arxiv.org/abs/1911.04474)

### Core Problem Addressed
Standard BiLSTM-CRF models process tokens sequentially ($O(N)$ sequential steps), preventing full utilization of GPU parallel compute. While standard Transformer encoders process all tokens in parallel, their vanilla sinusoidal positional embeddings and dot-product attention lose **directionality** and **relative distance awareness**, which are critical for NER boundary detection (e.g., distinguishing `B-PER` vs. `I-PER`).

### Parallelization & Architectural Mechanism
- Replaces recurrent BiLSTM layers with a fully-connected **Transformer Encoder**, enabling $O(1)$ sequential path length and massive matrix-multiplication parallelism on GPUs.
- Introduces **direction-aware and distance-aware attention** using relative positional encodings, plus an un-scaled attention variant so entity span boundaries are sharp.

### Mapping to Our Implementation
In [`src/model.py`](file:///e:/Sem-5/pgc%20cp/src/model.py), `ParallelSelfAttention` uses PyTorch's fused `F.scaled_dot_product_attention` (which dispatches to FlashAttention / Memory-Efficient Attention kernels on CUDA) combined with a learnable **TENER-style relative distance bias** (`self.rel_bias`).

---

## 2. Parallel Instance Query Network for Named Entity Recognition (PIQN)
- **Authors:** Yongliang Shen, Xiaobin Wang, Zeqi Tan, et al. (Zhejiang University & Alibaba DAMO Academy)
- **Reference:** [arXiv:2203.10545](https://arxiv.org/abs/2203.10545)

### Core Problem Addressed
Span-based and MRC-based NER models often require running a separate forward pass per entity type or decoding entities sequentially, which scales poorly and underutilizes GPU batch parallelism.

### Parallelization & Architectural Mechanism
- Introduces **global, learnable parallel instance queries** that attend to the Transformer-encoded token sequence simultaneously.
- Models entity extraction as a **one-to-many Linear Assignment Problem (LAP)**, extracting all flat and nested entities in a **single parallel forward pass** rather than type-by-type or token-by-token autoregressive steps.

### Mapping to Our Implementation
Our `ParallelTransformerNER` performs **non-autoregressive parallel token classification** across all sequence positions in one forward pass, avoiding sequential CRF/autoregressive decoding bottlenecks on the GPU.

---

## 3. PaDeLLM-NER: Parallel Decoding in Large Language Models for Named Entity Recognition
- **Authors:** Jinghui Lu, Ziwei Yang, Yanjie Wang, et al. (ByteDance / Chinese Academy of Sciences)
- **Reference:** [arXiv:2402.04838](https://arxiv.org/abs/2402.04838)

### Core Problem Addressed
Generative LLM-based NER suffers from severe **autoregressive decoding latency** on GPUs: generating entity mentions one token at a time is memory-bandwidth bound and leaves GPU Tensor Cores underutilized.

### Parallelization & Architectural Mechanism
- Proposes a **parallel decoding scheme** that generates all entity mentions simultaneously in a single step, drastically reducing decoding sequence length.
- Achieves **1.76x to 10.22x** GPU inference speedups over standard autoregressive decoding while preserving extraction accuracy.

### Mapping to Our Implementation
Our benchmarking suite ([`src/benchmark.py`](file:///e:/Sem-5/pgc%20cp/src/benchmark.py)) directly demonstrates why parallel Transformer processing outperforms sequential architectures on GPUs, and further accelerates throughput using:
1. **Automatic Mixed Precision (FP16)** to engage NVIDIA Tensor Cores.
2. **Length-Sorted Smart Batching** (`SmartBatchSampler` in [`src/data.py`](file:///e:/Sem-5/pgc%20cp/src/data.py)) to eliminate padding waste.
3. **Pinned Memory & Non-Blocking H2D Transfers** for CPU-GPU overlap.

---

## Comparative Summary

| Paper | Primary Bottleneck Solved | Parallelization Strategy | Key Takeaway for GPU NER |
| :--- | :--- | :--- | :--- |
| **TENER** (arXiv:1911.04474) | Sequential BiLSTM ($O(N)$ steps) | Parallel self-attention + relative distance/direction bias | Transformers parallelize across tokens while preserving span boundaries |
| **PIQN** (arXiv:2203.10545) | Per-type / sequential entity queries | Learnable parallel instance queries + LAP | Extract all entities in a single parallel pass |
| **PaDeLLM-NER** (arXiv:2402.04838) | Autoregressive token-by-token decoding | Simultaneous parallel entity mention decoding | 1.76x–10.22x GPU speedup by eliminating sequential decoding |
