"""Score the quantized Q4 model on YOUR laptop through Ollama, and measure speed.
Run (Ollama app open):  python src/eval_ollama.py scam-sms
Writes results/predictions_q4.json and results/q4_scores.json."""
import json
import os
import statistics
import sys
import time

import requests

sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT, SYSTEM, read_jsonl, parse, metrics, mask_numbers  # noqa: E402

MODEL = sys.argv[1] if len(sys.argv) > 1 else "scam-sms"
URL = "http://localhost:11434/api/chat"
OPTIONS = {"temperature": 0, "num_predict": 120, "num_thread": 4}  # set num_thread = physical cores


def ask(text):
    body = {"model": MODEL, "stream": False, "think": False, "keep_alive": "30m", "options": OPTIONS,
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": mask_numbers(text)}]}
    return requests.post(URL, json=body, timeout=300).json()


test = read_jsonl(ROOT / "data" / "test_handwritten.jsonl")
ask("warm-up message")  # loads the model into memory; not timed

preds, secs, tps = [], [], []
for i, t in enumerate(test):
    start = time.time()
    r = ask(t["text"])
    secs.append(time.time() - start)
    if r.get("eval_duration"):
        tps.append(r["eval_count"] / (r["eval_duration"] / 1e9))
    p = parse(r["message"]["content"])
    preds.append({**t, "pred": p})
    print(f"{i + 1:3d}/{len(test)} gold={t['label']:10s} pred={p['label']:10s} {secs[-1]:.1f}s")

gold = [t["label"] for t in test]
pl = [p["pred"]["label"] for p in preds]
report = {"overall": metrics(gold, pl),
          "median_seconds_per_sms": round(statistics.median(secs), 2),
          "median_tokens_per_second": round(statistics.median(tps), 1) if tps else None}
for g in sorted({t.get("group", "") for t in test}):
    idx = [i for i, t in enumerate(test) if t.get("group", "") == g]
    report[g] = metrics([gold[i] for i in idx], [pl[i] for i in idx])
(ROOT / "results").mkdir(exist_ok=True)
(ROOT / "results" / "predictions_q4.json").write_text(json.dumps(preds, indent=2, ensure_ascii=False))
(ROOT / "results" / "q4_scores.json").write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
