"""Shared helpers: system prompt, number masking, JSON parsing, metrics."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LABELS = ("scam", "suspicious", "safe")
SYSTEM = (ROOT / "prompts" / "system.txt").read_text(encoding="utf-8").strip()

# Pakistani mobile numbers: 03001234567, 0300-1234567, +92 300 1234567, 0092-300-1234567, 03XX-XXXXXXX
MOBILE = re.compile(r"(?:(?:\+92|0092|\b0)[\s-]?3\d{2}[\s-]?\d{7}|\b03XX-?X{7})\b", re.I)
# web links, with or without http:// ("me" counts only with a path, as in wa.me/...)
LINK = re.compile(
    r"(?:https?://|www\.)[^\s|]*[^\s|.,;:!?)\]]"
    r"|\b(?:[a-z0-9-]+\.)+(?:com|pk|ly|net|org|info|xyz|co|app|online|site|link|top|club|shop|live|biz|io|gl|cc|tk)"
    r"\b(?:/[^\s|]*[^\s|.,;:!?)\]])?"
    r"|\b[a-z0-9-]+\.me/[^\s|]*[^\s|.,;:!?)\]]", re.I)
# one-time codes and PINs: 4-8 digits tied to a code word. Amounts and short codes like 8171 stay.
CODE_AFTER = re.compile(r"\b((?:OTP|code|PIN|passcode)\b(?:(?!\b(?:Rs|PKR|fee)\b)[^\d.\n]){0,20}?)"
                        r"(?!8171\b)\d{4,8}\b", re.I)
CODE_BEFORE = re.compile(r"(?<!Rs )(?<!PKR )\b(?!8171\b)\d{4,8}\b"
                         r"(?=\s+(?:is|hai)\s+(?:your|aapka|apka|the)\b[\w ]{0,20}?\b(?:OTP|code|PIN)\b)", re.I)


def mask_numbers(text: str) -> str:
    """The one masking step used for training, testing and the app:
    mobile numbers -> [PHONE], links -> [LINK], one-time codes -> [OTP].
    Short codes (8171), UAN helplines (111-xxx-xxx) and amounts are left untouched."""
    text = LINK.sub("[LINK]", text)
    text = MOBILE.sub("[PHONE]", text)
    text = CODE_AFTER.sub(r"\1[OTP]", text)
    return CODE_BEFORE.sub("[OTP]", text)


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def target(row) -> str:
    """The exact assistant answer the model learns to produce."""
    return json.dumps({"label": row["label"], "type": row["type"], "reason": mask_numbers(row["reason"])},
                      ensure_ascii=False)


def to_chat(row) -> dict:
    """One labelled SMS -> one chat example in the starter repo's format."""
    return {"messages": [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": mask_numbers(row["text"])},
        {"role": "assistant", "content": target(row)},
    ]}


def parse(raw: str) -> dict:
    """Model output -> dict. Anything unreadable becomes label 'invalid'."""
    raw = re.sub(r"<think>.*?</think>", "", raw or "", flags=re.S)
    m = re.search(r"\{.*\}", raw, flags=re.S)
    try:
        d = json.loads(m.group(0))
        label = str(d.get("label", "")).strip().lower()
    except Exception:
        return {"label": "invalid", "type": "", "reason": (raw or "")[:200]}
    if label not in LABELS:
        label = "invalid"
    return {"label": label, "type": d.get("type", ""), "reason": d.get("reason", "")}


def metrics(gold, pred) -> dict:
    """accuracy: exact 3-class match. scam_caught: real scams flagged scam OR suspicious.
    false_alarms: real safe messages flagged. invalid_output: answers that were not valid JSON."""
    flag = lambda p: p in ("scam", "suspicious")
    n = max(len(gold), 1)
    scams = [p for g, p in zip(gold, pred) if g == "scam"]
    safes = [p for g, p in zip(gold, pred) if g == "safe"]
    return {
        "n": len(gold),
        "accuracy": round(100 * sum(g == p for g, p in zip(gold, pred)) / n, 1),
        "scam_caught": round(100 * sum(map(flag, scams)) / max(len(scams), 1), 1),
        "false_alarms": round(100 * sum(map(flag, safes)) / max(len(safes), 1), 1),
        "invalid_output": round(100 * sum(p == "invalid" for p in pred) / n, 1),
    }


def normalise(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", mask_numbers(text).lower()).strip()
