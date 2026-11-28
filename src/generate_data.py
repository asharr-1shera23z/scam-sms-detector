"""Generate synthetic, labelled SMS with a large Qwen "teacher" model.

Works with any OpenAI-compatible endpoint (ModelScope API-Inference, Alibaba Cloud
Model Studio / DashScope, ...). Set three environment variables first:

  PowerShell:  $env:QWEN_BASE_URL="https://api-inference.modelscope.cn/v1"
               $env:QWEN_API_KEY="<your ModelScope access token>"
               $env:QWEN_MODEL="Qwen/Qwen3-235B-A22B-Instruct-2507"   # any large Qwen you can reach

Then:  python src/generate_data.py            (writes data/raw/<label>__<slug>.jsonl)
Re-running skips categories that already have a file, so a crash costs nothing.
"""
import json
import os
import random
import re
import sys
import time

from openai import OpenAI

sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT, LABELS  # noqa: E402

PER_BATCH = 20

# (label, category description, number of batches). Total about 860 messages.
# UNSEEN styles (fake PTA SIM block, FBR tax refund, crypto/investment groups) are deliberately
# NOT here: they only appear in the hand-written test set, to prove generalisation.
CATEGORIES = [
    ("scam", "fake BISP / Ehsaas / Benazir cash programme payment or prize asking to call a 03XX number or send a fee", 3),
    ("scam", "fake JazzCash or Easypaisa account-block / verification warning asking to call or share a code", 3),
    ("scam", "fake bank KYC / ATM card block / account update with a link or phone number", 2),
    ("scam", "fake job or daily-earning offer (online work, Amazon/Daraz task) needing a registration fee", 2),
    ("scam", "lottery, lucky draw, Jeeto Pakistan or brand prize asking for a fee or personal details", 2),
    ("scam", "fake courier / TCS / Leopards / Pakistan Post parcel held, pay release or customs fee", 2),
    ("scam", "'I sent money to your number by mistake, please send it back' wrong-number scam", 2),
    ("scam", "relative or friend emergency (son arrested, accident, hospital) asking to send money urgently", 2),
    ("scam", "message asking the reader to share an OTP, PIN or verification code", 2),
    ("suspicious", "unknown short link (bit.ly etc.) promising a gift, free data or reward, no direct payment request", 2),
    ("suspicious", "loan offer from an unknown sender or unknown app", 2),
    ("suspicious", "'save my number and WhatsApp me' from an unknown person", 2),
    ("suspicious", "survey or quiz with a reward from an unverified sender", 1),
    ("suspicious", "pushy promotion from a brand that cannot be verified", 1),
    ("safe", "OTP or verification code that says do not share it with anyone", 2),
    ("safe", "genuine bank debit or credit alert with amount, account ending digits and an official UAN helpline", 3),
    ("safe", "JazzCash / Easypaisa transaction receipt with transaction ID", 2),
    ("safe", "Daraz / TCS / Leopards delivery update with an official tracking site", 2),
    ("safe", "telecom bundle, balance or bill notice from Jazz, Zong, Telenor or Ufone", 2),
    ("safe", "family and friends chat (plans, greetings, asking about health) in Roman Urdu", 3),
    ("safe", "school, university or office notice (holiday, exam date, meeting)", 2),
    ("safe", "HARD NEGATIVE: a genuine message that sounds alarming or rewarding but asks for nothing "
             "risky, e.g. 'account debited, if not you call our helpline 111-xxx-xxx', 'congrats on your result'", 4),
]

PROMPT = """Write {n} different realistic SMS messages as received in Pakistan.
Category: {desc}
Label to assign: {label}

Variety rules (very important):
- Language mix: about 40% Roman Urdu, 30% English, 30% code-mixed Urdu/English. No Urdu script.
- Vary length (8 to 60 words), tone, spelling mistakes, sender style, amounts (PKR), brand names.
- Phone numbers must be fake, in the form 03XX-XXXXXXX or 03001234567 style. Never real names of private people.
- Each message must be clearly different from the others, not the same template with swapped words.

Return ONLY a JSON array. Each item: {{"text": "...", "label": "{label}", "type": "<short category, 2-5 words>",
"reason": "<one short sentence in simple English a grandparent understands>"}}"""


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower())[:40].strip("-")


def ask(client, model, prompt):
    for attempt in range(4):
        try:
            r = client.chat.completions.create(
                model=model, temperature=0.9,
                messages=[{"role": "user", "content": prompt}])
            text = r.choices[0].message.content
            text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
            return json.loads(re.search(r"\[.*\]", text, flags=re.S).group(0))
        except Exception as e:  # network error, rate limit or bad JSON: wait and retry
            print("  retry", attempt + 1, type(e).__name__, str(e)[:120])
            time.sleep(5 * (attempt + 1))
    return []


def main():
    client = OpenAI(base_url=os.environ["QWEN_BASE_URL"], api_key=os.environ["QWEN_API_KEY"])
    model = os.environ["QWEN_MODEL"]
    out_dir = ROOT / "data" / "raw"
    out_dir.mkdir(parents=True, exist_ok=True)
    for label, desc, batches in CATEGORIES:
        path = out_dir / f"{label}__{slug(desc)}.jsonl"
        if path.exists():
            print("skip", path.name)
            continue
        rows = []
        for b in range(batches):
            items = ask(client, model, PROMPT.format(n=PER_BATCH, desc=desc, label=label))
            for it in items:
                if isinstance(it, dict) and it.get("text") and it.get("label") in LABELS:
                    it["label"] = label  # trust our category, not the teacher's relabelling
                    it["source"] = f"synthetic:{model}"
                    rows.append(it)
            print(f"{label:10s} {desc[:50]:50s} batch {b + 1}/{batches}: {len(rows)} total")
        if not rows:  # API failed: write nothing so a re-run retries this category
            continue
        random.shuffle(rows)
        with open(path, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
