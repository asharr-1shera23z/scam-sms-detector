# CLAUDE.md: Scam SMS Detector (Qwen Local Hackathon 2026)

You are helping a 2-person team finish a hackathon entry **today**. Read this file first, then
`docs/HACKATHON_CONTEXT.md` (rules, links, submission format) and `docs/WORKFLOW_2_PEOPLE.md` (the plan).

## HARD DEADLINE
- **Saturday 28 November 2026, 23:59 PKT = 18:59 UTC.** The PR's *creation time* is what counts.
  A PR created at 19:00:00 UTC or later gets a `late` label and is **not judged**.
- Team target: PR open by **22:00 PKT**. Open it early and keep pushing to the same branch.
- Always prefer the simplest path that finishes. A finished, honest entry beats an unfinished better one.

## The project in one paragraph
An offline Qwen3-0.6B model, fine-tuned with LoRA, that reads one Pakistani SMS (Roman Urdu / English /
code-mixed) and replies with exactly one JSON object `{"label": "scam"|"suspicious"|"safe", "type": "...",
"reason": "one simple sentence"}`. It is quantized to Q4_K_M GGUF and runs through Ollama on an Intel Core i5-1135G7
(11th gen) laptop, CPU only, Wi-Fi off. Demo is a Gradio page with red/yellow/green verdicts.
Users: Pakistani families, especially elderly relatives who receive fake BISP, JazzCash, courier and prize SMS.

## Key decisions (don't change these without asking the user)
- **Base model: `Qwen/Qwen3-0.6B`** (alias `tiny` in the starter repo). The original playbook said
  Qwen3.5-0.8B, but the starter notebook only supports text-only Qwen3 (it lists Qwen3.5 as multimodal,
  not selectable). Qwen3-1.7B (`starter`) only if there is spare time.
- **Training**: the starter repo's Colab notebook (Unsloth, LoRA r16/alpha32), with our data and
  overrides `epochs 2, batch_size 8, gradient_accumulation_steps 2, max_seq_length 512` (see `colab_cell.py`).
- **Data**: ~860 synthetic SMS from a large Qwen "teacher" model (22 categories in `src/generate_data.py`)
  plus **100 AI-assisted synthetic test SMS** (drafted with Claude, human review pending, see
  `docs/TEST_SET.md`) that are never used for training. Never describe them as hand-written.
- **Three scam families are held out of training** on purpose (fake PTA SIM block, fake FBR tax refund,
  crypto/investment groups). They appear only in the test set as group `scam_unseen`.
- **One masking step everywhere** (training, test, app): mobile numbers -> `[PHONE]`, links -> `[LINK]`,
  one-time codes -> `[OTP]` (changed 28 Nov, replaces `03XX-XXXXXXX`; the model cannot tell an official domain
  from a fake one). Short codes (8171) and UAN helplines (111-xxx-xxx) stay. `src/common.py:mask_numbers` does this.
- **One system prompt everywhere**: `prompts/system.txt`. Never edit it after training starts.
- **Thinking mode off** (`enable_thinking=false`). The parser also strips `<think>` blocks.

## Repo layout
```
prompts/system.txt          the single system prompt
src/common.py               mask_numbers, to_chat, parse, metrics, read/write jsonl
src/generate_data.py        teacher-model data generation (OpenAI-compatible API, resumable)
src/build_splits.py         clean, dedupe, leakage check, 90/10 split -> data/chat/{train,valid,eval}.jsonl
src/baseline.py             TF-IDF char n-gram + logistic regression baseline
src/score_comparison.py     notebook comparison.json -> our 4 metrics + README table
src/eval_ollama.py          Q4 model accuracy + speed on the laptop via Ollama
src/app.py                  offline Gradio demo
colab_cell.py               paste into the starter notebook after the Settings cell
Modelfile                   Ollama import for the downloaded GGUF
model.yaml.draft            showcase form, pre-filled
data/test_handwritten.jsonl 100 AI-assisted test SMS (file name is historical)
data/raw/                   generator output, one file per category
data/chat/                  files uploaded to Colab (messages-only chat JSONL) + eval_meta.jsonl
results/                    all scores and predictions (commit these)
docs/                       hackathon context, labelling rules, 2-person workflow
```

## Data formats
- Raw / test row: `{"text", "label", "type", "reason", "group"}`. `group` only in the test set:
  `scam_seen | scam_unseen | suspicious | safe_everyday | safe_hard`.
- Chat row (what the notebook reads): `{"messages":[{"role":"system",...},{"role":"user",...},{"role":"assistant",...}]}`.
  `eval.jsonl` must contain messages only; groups live in `data/chat/eval_meta.jsonl` (same order).
- Validate before uploading: `python <fork>/scripts/validate_dataset.py data/chat/train.jsonl data/chat/valid.jsonl data/chat/eval.jsonl`.

## Labelling rules (short)
- **scam**: clearly trying to steal money, codes or personal details.
- **suspicious**: red flags (unknown links, too-good offers, pushy unknown sender) but not clearly a scam.
- **safe**: normal message with no harmful request (OTP that says don't share, real bank alert, delivery, family).
- Tie-breakers: asks you to *share* a code → scam; *gives* a code + "don't share" → safe. Call/WhatsApp a 03XX
  number to claim money or unblock → scam; official UAN and asks nothing → safe. Pay a fee to receive money /
  prize / job / parcel → scam. Link + reward but no money request → suspicious; link + log in/pay → scam.
  Full rules: `docs/labelling_rules.md`.

## Metrics (same four everywhere, overall + per group)
accuracy (exact 3-class) · scam_caught (real scams flagged scam OR suspicious) · false_alarms (real safe
flagged) · invalid_output (not valid JSON / unknown label). Four systems are compared: keyword baseline,
base Qwen3-0.6B, fine-tuned (notebook), fine-tuned Q4 in Ollama on the laptop.

## Environment notes
- Team laptop: Windows, Intel Core i5-1135G7 (11th gen), CPU only. Use PowerShell syntax for commands given to the user
  (`$env:VAR="..."`, backtick line continuation). Training happens on Colab T4 (Kaggle T4 as backup).
- Ollama API: `http://localhost:11434/api/chat`. Model name after import: `scam-sms`.
- Set `num_thread` in `src/eval_ollama.py` and `src/app.py` to the laptop's physical core count.

## Rules for you (Claude Code)
- Never commit model weights, `.gguf` files, tokens or API keys. Add them to `.gitignore`.
- Never put real phone numbers or real names in data. Never let a test SMS leak into training.
- Report real numbers only, including failures. Don't invent results for README or model.yaml.
- Keep the showcase PR to **one folder**: `showcase/qwen-local-hackathon-2026/scam-sms-detector/`
  with `model.yaml` + `README.md`, no file over 5 MB. Schema rules are in `docs/HACKATHON_CONTEXT.md`.
- When something breaks, propose the fallback from `docs/WORKFLOW_2_PEOPLE.md` instead of a deep rabbit hole.
