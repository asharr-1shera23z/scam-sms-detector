"""Clean the data and write the three chat files the starter notebook expects.

Inputs
  data/raw/*.jsonl          synthetic messages from generate_data.py (and any you wrote by hand)
  data/test_handwritten.jsonl   AI-assisted synthetic test set, one object per line:
        {"text": ..., "label": ..., "type": ..., "reason": ..., "group": "scam_seen"}

Outputs (upload these three to Colab)
  data/chat/train.jsonl  data/chat/valid.jsonl  data/chat/eval.jsonl   (messages only)
  data/chat/eval_meta.jsonl   label + group per eval line, same order (keep for scoring)
  data/clean_train.jsonl      plain rows for the keyword baseline
"""
import os
import random
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT, LABELS, read_jsonl, write_jsonl, to_chat, normalise, mask_numbers  # noqa: E402
from check_leakage import canonical, UNSEEN  # noqa: E402

random.seed(42)


def grams(s, n=5):
    return {s[i:i + n] for i in range(max(len(s) - n + 1, 1))}


def main():
    test = read_jsonl(ROOT / "data" / "test_handwritten.jsonl")
    synth = []
    for p in sorted((ROOT / "data" / "raw").glob("*.jsonl")):
        synth += read_jsonl(p)
    print("synthetic rows read:", len(synth), "| test rows:", len(test))

    # 1. basic cleaning + exact de-duplication
    seen, clean = set(), []
    for r in synth:
        if r.get("label") not in LABELS or not str(r.get("text", "")).strip():
            continue
        if not r.get("type") or not r.get("reason"):
            continue
        key = normalise(r["text"])
        if len(key) < 15 or key in seen:
            continue
        seen.add(key)
        r["text"] = mask_numbers(r["text"].strip())
        clean.append(r)

    # the held-out scam families must not appear in training under any label
    held = [r for r in clean if any(re.search(p, r["text"], re.I) for p in UNSEEN.values())]
    clean = [r for r in clean if r not in held]
    print("dropped for mentioning a held-out family:", len(held))

    # 2. leakage check: drop any training message too close to a test message
    test_grams = [grams(canonical(t["text"])) for t in test]
    kept, dropped = [], 0
    for r in clean:
        g = grams(canonical(r["text"]))
        if any(len(g & tg) / max(len(g | tg), 1) > 0.5 for tg in test_grams):
            dropped += 1
            continue
        kept.append(r)
    print("dropped for near-duplicate of a test message:", dropped)

    # 3. stratified 90/10 train/valid split
    random.shuffle(kept)
    train, valid = [], []
    for label in LABELS:
        rows = [r for r in kept if r["label"] == label]
        cut = max(1, len(rows) // 10)
        valid += rows[:cut]
        train += rows[cut:]
    random.shuffle(train)
    random.shuffle(valid)

    out = ROOT / "data" / "chat"
    write_jsonl(out / "train.jsonl", [to_chat(r) for r in train])
    write_jsonl(out / "valid.jsonl", [to_chat(r) for r in valid])
    write_jsonl(out / "eval.jsonl", [to_chat(r) for r in test])
    write_jsonl(out / "eval_meta.jsonl", [{"label": t["label"], "group": t.get("group", "")} for t in test])
    write_jsonl(ROOT / "data" / "clean_train.jsonl", train)
    print("train", len(train), Counter(r["label"] for r in train))
    print("valid", len(valid), Counter(r["label"] for r in valid))
    print("eval ", len(test), Counter(t.get("group", "") for t in test))


if __name__ == "__main__":
    main()
