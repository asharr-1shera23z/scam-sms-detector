"""Turn the notebook's comparison.json (base vs fine-tuned answers on eval.jsonl) into our metrics.
Run:  python src/score_comparison.py path/to/comparison.json
Writes results/notebook_scores.json and prints a markdown table for the README."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT, read_jsonl, parse, metrics  # noqa: E402

records = json.load(open(sys.argv[1], encoding="utf-8"))
meta = read_jsonl(ROOT / "data" / "chat" / "eval_meta.jsonl")
assert len(records) == len(meta), "comparison.json and eval_meta.jsonl must have the same length/order"
gold = [m["label"] for m in meta]
groups = sorted({m["group"] for m in meta})

out = {}
for col in ["base_output", "finetuned_output"]:
    pred = [parse(r[col])["label"] for r in records]
    out[col] = {"overall": metrics(gold, pred)}
    for g in groups:
        idx = [i for i, m in enumerate(meta) if m["group"] == g]
        out[col][g] = metrics([gold[i] for i in idx], [pred[i] for i in idx])

(ROOT / "results").mkdir(exist_ok=True)
(ROOT / "results" / "notebook_scores.json").write_text(json.dumps(out, indent=2))

print("| Model | Accuracy | Scams caught | False alarms | Invalid JSON |")
print("| --- | ---: | ---: | ---: | ---: |")
for col, name in [("base_output", "Qwen3-0.6B base"), ("finetuned_output", "Qwen3-0.6B + LoRA")]:
    m = out[col]["overall"]
    print(f"| {name} | {m['accuracy']}% | {m['scam_caught']}% | {m['false_alarms']}% | {m['invalid_output']}% |")
print("\nPer group (fine-tuned):")
for g in groups:
    print(g, out["finetuned_output"][g])
