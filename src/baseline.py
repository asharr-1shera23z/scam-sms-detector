"""Non-LLM baseline: character TF-IDF + logistic regression. Answers 'why not just keywords?'.
Run:  python src/baseline.py      (needs data/clean_train.jsonl and data/test_handwritten.jsonl)"""
import json
import os
import sys

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT, read_jsonl, metrics, mask_numbers  # noqa: E402

train = read_jsonl(ROOT / "data" / "clean_train.jsonl")
test = read_jsonl(ROOT / "data" / "test_handwritten.jsonl")

clf = make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2),
                    LogisticRegression(max_iter=2000, class_weight="balanced"))
clf.fit([r["text"] for r in train], [r["label"] for r in train])
pred = list(clf.predict([mask_numbers(t["text"]) for t in test]))
gold = [t["label"] for t in test]

report = {"overall": metrics(gold, pred)}
for g in sorted({t.get("group", "") for t in test}):
    idx = [i for i, t in enumerate(test) if t.get("group", "") == g]
    report[g] = metrics([gold[i] for i in idx], [pred[i] for i in idx])
(ROOT / "results").mkdir(exist_ok=True)
(ROOT / "results" / "baseline.json").write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
