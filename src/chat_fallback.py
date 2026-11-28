"""Fallback data generation through Qwen Chat (chat.qwen.ai) using copy and paste.

Run:  python src/chat_fallback.py
For each category the script copies a prompt to your clipboard. Paste it into a NEW chat,
wait for the answer, copy the answer (the copy button), come back and press Enter.
Saved categories are skipped when you run it again.
Name labels to do only those:  python src/chat_fallback.py suspicious safe
"""
import json
import os
import re
import subprocess
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT, mask_numbers, normalise, read_jsonl, write_jsonl  # noqa: E402
from generate_data import CATEGORIES, PROMPT, slug  # noqa: E402

URDU = re.compile(r"[؀-ۿ]")
# the three scam families held out of training must never enter it
HELD_OUT = re.compile(r"\b(PTA|FBR|crypto\w*|bitcoin|forex)\b", re.I)


def set_clipboard(text):
    subprocess.run("clip", input=text.encode("ascii", "replace"), check=True)


def get_clipboard():
    cmd = "[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-Clipboard -Raw"
    out = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, check=True)
    return out.stdout.decode("utf-8", errors="replace")


def extract(reply):
    """Every {...} object in the reply (the items are flat, so this survives a cut-off array)."""
    items = []
    for chunk in re.findall(r"\{[^{}]*\}", reply):
        try:
            items.append(json.loads(chunk))
        except json.JSONDecodeError:
            pass
    return items


def clean(items, label, model, seen):
    rows = []
    for it in items:
        text, kind, reason = (str(it.get(k, "")).strip() for k in ("text", "type", "reason"))
        if not (text and kind and reason) or text == "..." or URDU.search(text):
            continue
        if label != "safe" and HELD_OUT.search(text):
            continue
        key = normalise(text)
        if len(key) < 15 or key in seen:
            continue
        seen.add(key)
        rows.append({"text": mask_numbers(text), "label": label, "type": kind, "reason": reason,
                     "source": f"synthetic:{model} via chat.qwen.ai {date.today()}"})
    return rows


def main():
    only = set(sys.argv[1:])
    if only - {"scam", "suspicious", "safe"}:
        sys.exit("Use only these labels: scam suspicious safe")
    model = input("Exact model name shown in Qwen Chat (e.g. Qwen3-Max): ").strip()
    if not model:
        sys.exit("Model name is required (it goes in the README).")
    out_dir = ROOT / "data" / "raw"
    out_dir.mkdir(parents=True, exist_ok=True)
    seen = {normalise(r["text"]) for p in out_dir.glob("*.jsonl") for r in read_jsonl(p)}

    for i, (label, desc, batches) in enumerate(CATEGORIES, 1):
        if only and label not in only:
            continue
        path = out_dir / f"{label}__{slug(desc)}.jsonl"
        if path.exists() and read_jsonl(path):
            continue
        n = 40 if batches >= 3 else 25
        set_clipboard(PROMPT.format(n=n, desc=desc, label=label))
        print(f"\n[{i}/{len(CATEGORIES)}] {label}: {desc[:70]}")
        print("  Prompt copied. Paste in a new chat, then copy the whole answer.")
        while True:
            cmd = input("  Press Enter to import (s = skip, q = quit): ").strip().lower()
            if cmd in ("s", "q"):
                break
            reply = get_clipboard().lstrip(chr(0xFEFF))
            if reply.lstrip().startswith("Write "):
                print("  The clipboard still has the prompt. Copy Qwen's answer first.")
                continue
            rows = clean(extract(reply), label, model, seen)
            if len(rows) < 5:
                print(f"  Only {len(rows)} usable messages found. Copy the full answer and try again.")
                continue
            write_jsonl(path, rows)
            print(f"  Saved {len(rows)} messages.")
            break
        if cmd == "q":
            break

    total = sum(len(read_jsonl(p)) for p in out_dir.glob("*.jsonl"))
    print(f"\nTotal synthetic messages so far: {total}")


if __name__ == "__main__":
    main()
