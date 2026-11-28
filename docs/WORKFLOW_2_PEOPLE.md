# Workflow for 2 people (today, Sat 28 Nov, from ~15:15 PKT)

**P1 = Data + Eval + Write-up** (test set, data checks, baseline, scoring, README, model.yaml, PR, form)
**P2 = Model + Local + Demo** (data generation, Colab training, Ollama, Hugging Face, app, video, post)

Target: **PR open by 22:00 PKT**. Hard deadline 23:59 PKT (18:59 UTC, PR creation time).

## Step list (in order, with platform)

| Time (PKT) | Who | Platform | Step | Done when |
| --- | --- | --- | --- | --- |
| 15:15 | P1 | github.com | Fork `junaiddshaukat/finetune-anywhere`. Create public repo `scam-sms-detector`, push this kit, first commit | Repo public |
| 15:15 | P2 | Laptop | Install/update Ollama + Python 3.10+; `pip install -r requirements.txt`; `ollama run qwen3:0.6b --verbose`; note CPU, cores, RAM, GPU | Base model answers |
| 15:30 | P2 | modelscope.cn | Get access token + exact id of a large Qwen instruct model (API-Inference tab) | Have URL, key, model id |
| 15:35 | P2 | Laptop (PowerShell) | Set `QWEN_BASE_URL`, `QWEN_API_KEY`, `QWEN_MODEL`; `python src/generate_data.py` | ~860 rows in `data/raw/` |
| 15:35 | P1 | Laptop (editor) | Write **100 test SMS** into `data/test_handwritten.jsonl` (30 scam_seen, 15 scam_unseen, 15 suspicious, 25 safe_everyday, 15 safe_hard) | 100 lines, all with `group` |
| (fallback) | P2 | chat.qwen.ai | If API fails for 20 min: paste the generator prompt per category, save JSON to `data/raw/` | ≥ 400 rows |
| 15:50 | P2 | Laptop (app) | While data generates: `$env:SCAM_MODEL="qwen3:0.6b"; python src/app.py`, check UI at 127.0.0.1:7860 | App opens |
| 16:45 | P2 | Laptop | Spot-check 30 random generated rows, fix labels | Done |
| 16:50 | P1 | Laptop (PowerShell) | `python src/build_splits.py` then fork's `scripts/validate_dataset.py` on `data/chat/*.jsonl` | "Valid." |
| 16:55 | P1 | Laptop | `python src/baseline.py` | `results/baseline.json` |
| 17:00 | P2 | colab.research.google.com | Open fork's `paths/colab/finetune_unsloth_colab.ipynb`, T4 GPU, add `HF_TOKEN` secret, run cells 1–3 with `MODEL_ALIAS='tiny'` | Settings printed |
| 17:10 | P2 | Colab | New cell after Settings: paste `colab_cell.py`, upload train/valid/eval; run cells 5 → 15 | Loss going down |
| (fallback) | P2 | kaggle.com | No Colab GPU in 15 min → same notebook on Kaggle (GPU T4, Internet on) | Training runs |
| 17:10 | P1 | Laptop | Draft README sections: What it does, Why, Dataset, Training settings | Draft in repo |
| 18:00 | P2 | Colab → Laptop | Download `run-evidence.zip` + `*Q4_K_M.gguf`; push adapter to HF from Colab | Files on laptop |
| 18:05 | P1 | Laptop | `python src/score_comparison.py <path>/comparison.json`; read wrong answers, write 3–5 failure patterns | Before/after table |
| 18:05 | P2 | Laptop | Fix `FROM` in `Modelfile`; `ollama create scam-sms -f Modelfile`; `python src/eval_ollama.py scam-sms` (charger in, Chrome closed) | `results/q4_scores.json` |
| 18:45 | — | — | **Freeze the model. No retraining.** | — |
| 18:45 | P2 | huggingface.co | New model repo: GGUF + Modelfile + adapter + model card. New dataset repo: train/valid + test + labelling rules | Links open signed-out |
| 18:45 | P1 | Laptop / GitHub | Fill results table, Run-locally section, Before/after, What we learned; commit `results/` | README complete |
| 19:30 | P2 | Laptop (OBS or Win+G) | Wi-Fi OFF. Record 60–120 s video (script below) | Video file |
| 20:15 | P2 | linkedin.com (or X) | Post video natively; tag @junaiddshaukat + Qwen Pakistan; #QwenLocalHackathon; copy post URL | Post plays in incognito |
| 20:15 | P1 | github.com (fork) | Create `showcase/qwen-local-hackathon-2026/scam-sms-detector/model.yaml` + `README.md` | Files committed |
| 21:00 | P1 | github.com | Open PR to `main`, title `Showcase: Scam SMS Detector`; fix automated check | Check green |
| 21:30 | P1 | forms.gle/YXAUgFyoJ8TstaGeA | Fill form (PR link + post link); screenshot PR + form | **Submitted** |
| 23:59 | — | — | Hard deadline (buffer only) | — |

## Fallback ladder
| If by | Not happened | Do instead |
| --- | --- | --- |
| 16:15 | API data generation not working | Qwen Chat in browser, aim for 400 rows |
| 17:30 | No GPU on Colab | Kaggle T4; or ~250 examples, 1 epoch |
| 18:30 | GGUF export failed | Keep evidence ZIP (before/after proven); publish adapter; retry export on Kaggle |
| 19:30 | No fine-tuned model | `method: none`: base Qwen3 with our system prompt in Ollama + app; show real test outputs + baseline |
| 21:00 | Video not posted | 60 s raw screen capture, captions in post text |

## Video script (60–120 s, Wi-Fi visibly off)
1. 0:00–0:15 a BISP scam SMS: "Our families get these every week; elderly relatives fall for them."
2. 0:15–0:30 pipeline: "We fine-tuned Qwen3-0.6B to read an SMS and explain if it's a scam. It runs on this laptop, offline."
3. 0:30–1:05 paste 4 SMS (scam, unseen PTA scam, safe OTP, suspicious link); read verdicts; point at seconds per SMS.
4. 1:05–1:30 results table: base vs fine-tuned vs keyword baseline, unseen-scam score.
5. 1:30–1:45 one honest failure + repo/model links.

## Final checklist
- [ ] 100 hand-written test SMS, no real numbers/names
- [ ] Synthetic data generated; teacher model id + date recorded
- [ ] Validator says Valid; baseline scored
- [ ] Colab: base answers, training done, loss decreased, GGUF exported
- [ ] score_comparison table + failure patterns
- [ ] Ollama `scam-sms` works; eval_ollama speed numbers
- [ ] HF model + dataset public with cards
- [ ] Video posted with tags + hashtag
- [ ] PR: one folder, model.yaml + README.md, check green, created before 18:59 UTC
- [ ] Form filled; screenshots saved
