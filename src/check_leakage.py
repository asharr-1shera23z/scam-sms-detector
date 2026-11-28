"""Check training data against the test set. Read-only: prints a report, changes no data.
Run:  python src/check_leakage.py
Checks data/raw (everything generated) and, if present, data/chat/{train,valid}.jsonl."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT, read_jsonl, normalise, mask_numbers  # noqa: E402

NEAR = 0.5  # 5-gram Jaccard, the same limit build_splits.py uses
UNSEEN = {
    "PTA": r"\bPTA\b|\bIMEI\b",
    "FBR / tax refund": r"\bFBR\b|tax (refund|rebate)",
    "crypto / investment": r"crypto|bitcoin|\bUSDT\b|forex|trading|invest|double (your )?(money|paise)",
}


def canonical(text):
    """Same wording with a different link, code, number or amount counts as the same."""
    t = re.sub(r"\[(PHONE|LINK|OTP)\]", " x ", mask_numbers(text), flags=re.I)
    return normalise(re.sub(r"\d[\d,.]*", " 0 ", t))


def grams(s, n=5):
    return {s[i:i + n] for i in range(max(len(s) - n + 1, 1))}


def similarity(a, b):
    return len(a & b) / max(len(a | b), 1)


def load_training():
    rows = []
    for p in sorted((ROOT / "data" / "raw").glob("*.jsonl")):
        rows += [(f"raw/{p.name[:30]}", r["text"]) for r in read_jsonl(p)]
    for split in ("train", "valid"):
        p = ROOT / "data" / "chat" / f"{split}.jsonl"
        if p.exists():
            rows += [(f"chat/{split}", r["messages"][1]["content"]) for r in read_jsonl(p)]
    return rows


def main():
    test = [r["text"] for r in read_jsonl(ROOT / "data" / "test_handwritten.jsonl")]
    train = load_training()
    tc = [canonical(t) for t in test]
    tg = [grams(c) for c in tc]

    exact_in = len(tc) - len(set(tc))
    near_in = sum(similarity(tg[i], tg[j]) > NEAR for i in range(len(tg)) for j in range(i))
    print(f"test messages: {len(test)} | exact duplicates inside test: {exact_in} | near pairs: {near_in}")

    exact, near, best = [], [], 0.0
    for where, text in train:
        c = canonical(text)
        g = grams(c)
        score, i = max((similarity(g, t), i) for i, t in enumerate(tg))
        best = max(best, score)
        if c in tc:
            exact.append((where, tc.index(c) + 1, text))
        elif score > NEAR:
            near.append((where, i + 1, text))
    print(f"training rows checked: {len(train)} | exact matches with test: {len(exact)} "
          f"| near matches: {len(near)} | highest similarity: {best:.2f}")
    for kind, items in (("EXACT", exact), ("NEAR", near)):
        for where, i, text in items[:20]:
            print(f"  {kind} {where} ~ test #{i}: {text[:90]}")

    for family, pattern in UNSEEN.items():
        hits = [(w, t) for w, t in train if re.search(pattern, t, re.I)]
        print(f"unseen family '{family}': {len(hits)} training rows mention it")
        for where, text in hits[:5]:
            print(f"  {where}: {text[:90]}")
    in_chat = [e for e in exact + near if e[0].startswith("chat/")]
    print("RESULT:", "FAIL, test-like rows are in train/valid" if in_chat else
          "no test-like rows in train/valid (raw matches are removed by build_splits.py)")


if __name__ == "__main__":
    main()
