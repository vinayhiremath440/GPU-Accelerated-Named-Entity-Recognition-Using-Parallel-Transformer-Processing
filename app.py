import json
import os
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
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
from src.train_eval import predict_sentence, train_model

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
GPU_NAME = torch.cuda.get_device_name(0) if DEVICE.type == "cuda" else "CPU"

print(f"Initializing GPU-Accelerated Parallel Transformer NER on {DEVICE} ({GPU_NAME})...")
_corpus = generate_ner_corpus(num_samples=2500, seed=42)
_train_corpus = _corpus[:2000]
VOCAB = build_vocab(_train_corpus)
_train_ds = NERDataset(_train_corpus, VOCAB)
_train_loader = DataLoader(
    _train_ds,
    batch_sampler=SmartBatchSampler(_train_ds, batch_size=64, shuffle=True),
    pin_memory=(DEVICE.type == "cuda"),
    collate_fn=collate_ner_batch,
)

MODEL = ParallelTransformerNER(vocab_size=len(VOCAB), num_tags=len(TAG_TO_ID))
MODEL, TRAIN_TIME = train_model(MODEL, _train_loader, DEVICE, epochs=8, use_amp=True)
MODEL.eval()
print(f"Model ready! Trained in {TRAIN_TIME:.2f}s.")

BENCH_DATA = {}
if os.path.exists("results/benchmark_results.json"):
    with open("results/benchmark_results.json", "r", encoding="utf-8") as f:
        BENCH_DATA = json.load(f)

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>GPU-Accelerated Parallel Transformer NER</title>
<style>
  body { font-family: 'Segoe UI', Arial, sans-serif; background: #f8fafc; color: #0f172a; margin: 0; padding: 24px; }
  .container { max-width: 960px; margin: 0 auto; }
  .header { background: #0f172a; color: #fff; padding: 20px 28px; border-radius: 10px; border-bottom: 4px solid #2563eb; }
  .header h1 { margin: 0 0 6px 0; font-size: 22px; }
  .header p { margin: 0; color: #cbd5e1; font-size: 13px; }
  .card { background: #fff; border: 1px solid #cbd5e1; border-radius: 10px; padding: 20px 24px; margin-top: 20px; }
  textarea { width: 100%; box-sizing: border-box; padding: 12px; font-size: 15px; border: 1px solid #94a3b8; border-radius: 8px; resize: vertical; }
  .btn { background: #2563eb; color: #fff; border: none; padding: 10px 20px; font-size: 14px; font-weight: 600; border-radius: 6px; cursor: pointer; margin-top: 10px; }
  .btn:hover { background: #1d4ed8; }
  .btn-sec { background: #e2e8f0; color: #1e293b; margin-left: 8px; }
  .btn-sec:hover { background: #cbd5e1; }
  .tokens { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 16px; }
  .tok { padding: 6px 10px; border-radius: 6px; font-size: 14px; font-weight: 500; border: 1px solid #cbd5e1; }
  .tag { font-size: 11px; font-weight: 700; margin-left: 6px; padding: 2px 5px; border-radius: 4px; }
  .PER { background: #dbeafe; border-color: #93c5fd; } .PER .tag { background: #2563eb; color: #fff; }
  .ORG { background: #dcfce7; border-color: #86efac; } .ORG .tag { background: #16a34a; color: #fff; }
  .LOC { background: #fef3c7; border-color: #fcd34d; } .LOC .tag { background: #d97706; color: #fff; }
  .MISC { background: #f3e8ff; border-color: #d8b4fe; } .MISC .tag { background: #9333ea; color: #fff; }
  .O { background: #f1f5f9; border-color: #e2e8f0; color: #475569; } .O .tag { display: none; }
  table { width: 100%; border-collapse: collapse; margin-top: 12px; font-size: 13.5px; }
  th { background: #0f172a; color: #fff; text-align: left; padding: 10px; }
  td { padding: 9px 10px; border-bottom: 1px solid #e2e8f0; }
  tr:nth-child(even) { background: #f8fafc; }
  .meta { font-size: 13px; color: #475569; margin-top: 10px; }
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <h1>GPU-Accelerated Named Entity Recognition (Parallel Transformer)</h1>
    <p>Device: """ + GPU_NAME + """ | Training Time: """ + f"{TRAIN_TIME:.2f}s" + """ (8 Epochs, FP16 AMP)</p>
  </div>

  <div class="card">
    <h3 style="margin-top:0;">Live NER Prediction</h3>
    <textarea id="inputText" rows="2">Dr. Elena Rostova developed CUDA at NVIDIA Corporation in San Francisco</textarea>
    <div>
      <button class="btn" onclick="predict()">Analyze Entities</button>
      <button class="btn btn-sec" onclick="setSample('Prof. Alan Turing researched Transformer at Stanford University in London')">Sample 2</button>
    </div>
    <div id="result" class="tokens"></div>
    <div id="latency" class="meta"></div>
  </div>

  <div class="card">
    <h3 style="margin-top:0;">CPU vs. GPU &amp; Smart Batching Benchmarks</h3>
    <table>
      <thead>
        <tr><th>Configuration</th><th>Tokens/sec</th><th>Sentences/sec</th><th>Latency (ms)</th><th>Padding Eff.</th><th>Peak GPU Mem</th></tr>
      </thead>
      <tbody id="benchBody"></tbody>
    </table>
  </div>
</div>

<script>
const benchData = """ + json.dumps(BENCH_DATA) + """;
const tbody = document.getElementById('benchBody');
for (const [name, r] of Object.entries(benchData)) {
  const tr = document.createElement('tr');
  tr.innerHTML = `<td><b>${name}</b></td><td>${r.tokens_per_sec}</td><td>${r.sentences_per_sec}</td><td>${r.avg_latency_ms_per_batch}</td><td>${r.padding_efficiency_pct}%</td><td>${r.peak_gpu_mem_mb} MB</td>`;
  tbody.appendChild(tr);
}

function setSample(txt) {
  document.getElementById('inputText').value = txt;
  predict();
}

async function predict() {
  const text = document.getElementById('inputText').value.trim();
  if (!text) return;
  const res = await fetch('/predict', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({text})
  });
  const data = await res.json();
  const container = document.getElementById('result');
  container.innerHTML = '';
  for (const [tok, tag] of data.predictions) {
    const cls = tag === 'O' ? 'O' : tag.split('-')[1];
    const div = document.createElement('div');
    div.className = `tok ${cls}`;
    div.innerHTML = `${tok}<span class="tag">${tag}</span>`;
    container.appendChild(div);
  }
  document.getElementById('latency').textContent = `GPU Inference Time: ${data.latency_ms} ms`;
}
predict();
</script>
</body>
</html>
"""


class NERHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode("utf-8"))

    def do_POST(self):
        if self.path != "/predict":
            self.send_response(404)
            self.end_headers()
            return
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length).decode("utf-8"))
        tokens = body.get("text", "").split()

        if DEVICE.type == "cuda":
            torch.cuda.synchronize()
        t0 = time.perf_counter()
        preds = predict_sentence(MODEL, tokens, VOCAB, DEVICE)
        if DEVICE.type == "cuda":
            torch.cuda.synchronize()
        latency_ms = round((time.perf_counter() - t0) * 1000, 2)

        resp = json.dumps({"predictions": preds, "latency_ms": latency_ms}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-type", "application/json")
        self.end_headers()
        self.wfile.write(resp)

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), NERHandler)
    print("Web interface running at http://127.0.0.1:8000 (Press Ctrl+C to stop)")
    server.serve_forever()
