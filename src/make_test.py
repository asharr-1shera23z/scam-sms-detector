"""Turn data/test_draft.txt (easy to type) into data/test_handwritten.jsonl and check it.
Run:  python src/make_test.py"""
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT, mask_numbers, normalise, write_jsonl  # noqa: E402

GROUPS = {"scam_seen": ("scam", 30), "scam_unseen": ("scam", 15), "suspicious": ("suspicious", 15),
          "safe_everyday": ("safe", 25), "safe_hard": ("safe", 15)}


def main():
    rows, errors, seen, group = [], [], set(), None
    lines = (ROOT / "data" / "test_draft.txt").read_text(encoding="utf-8-sig").splitlines()
    for no, line in enumerate(lines, 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]") and line[1:-1] in GROUPS:
            group = line[1:-1]
            continue
        parts = [x.strip() for x in line.split("|")]
        if group is None or len(parts) != 3 or not all(parts):
            errors.append(f"line {no}: expected 'SMS | type | reason' under a [group] header")
            continue
        text, kind, reason = parts
        if re.search(r"[؀-ۿ]", text):
            errors.append(f"line {no}: Urdu script, use Roman Urdu")
        if normalise(text) in seen:
            errors.append(f"line {no}: duplicate message")
        seen.add(normalise(text))
        rows.append({"text": mask_numbers(text), "label": GROUPS[group][0], "type": kind,
                     "reason": reason, "group": group,
                     "source": "AI-assisted synthetic (Claude)", "human_review": "pending"})

    count = Counter(r["group"] for r in rows)
    for g, (_, need) in GROUPS.items():
        print(f"{g:14s} {count[g]:3d} / {need}")
    print(f"{'total':14s} {len(rows):3d} / 100")
    if errors:
        print("\n".join(errors))
        sys.exit("Nothing written. Fix the lines above and run again.")
    write_jsonl(ROOT / "data" / "test_handwritten.jsonl", rows)
    print("wrote data/test_handwritten.jsonl")


if __name__ == "__main__":
    main()
