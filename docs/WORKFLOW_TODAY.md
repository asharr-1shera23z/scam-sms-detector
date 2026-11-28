# Today's workflow, updated at 16:20 PKT (Sat 28 Nov 2026)

We are about **1 hour behind** `WORKFLOW_2_PEOPLE.md` (nothing from the 15:15 steps is done yet).
The cut-off is still 23:59 PKT = 18:59 UTC (when the PR is *created*). Our own target is now **PR open by 21:45 PKT**.

## Laptop checked at 16:16 (replaces the "i5 8th gen" text in the docs)
- CPU: **Intel Core i5-1135G7 (11th gen)**, 4 cores / 8 threads, Iris Xe graphics (no NVIDIA GPU), **15.7 GB RAM** (sold as 16 GB)
- Python 3.14 (default) and 3.12 are installed; neither has openai/scikit-learn/gradio yet → use a **3.12 venv**
- **Ollama is not installed**
- git is installed; the project folder is **not a git repo yet**; no `gh` CLI
- `num_thread: 4` in `src/eval_ollama.py` and `src/app.py` already matches the physical cores

## Steps (we do them one at a time)

| # | PKT | Who | Where | Step | Done when |
| --- | --- | --- | --- | --- | --- |
| 1 | 16:20–16:45 | P2 | Laptop | Install Ollama; 3.12 venv + `pip install -r requirements.txt`; `ollama run qwen3:0.6b --verbose` | Base model answers; eval rate written down |
| 2 | 16:20–16:45 | P1 | github.com | Fork `junaiddshaukat/finetune-anywhere`; create public repo `scam-sms-detector`; `git init` + first push | Repo public, fork exists |
| 3 | 16:30–16:45 | P2 | modelscope.cn, huggingface.co | ModelScope access token + exact model id (API-Inference tab); HF **write** token | Have URL, key, model id, HF token |
| 4 | 16:45–17:45 | P2 | Laptop | Set `QWEN_*` vars, `python src/generate_data.py` (runs in background, resumable) | ~860 rows in `data/raw/` |
| 5 | 16:45–17:45 | P1 | Editor | **Hand-write 100 test SMS** → `data/test_handwritten.jsonl` (30 scam_seen, 15 scam_unseen, 15 suspicious, 25 safe_everyday, 15 safe_hard) | 100 valid lines; Claude checks format, counts, numbers |
| 6 | 17:45–18:00 | P2 | Laptop | Spot-check 30 generated rows; fix labels | Done |
| 7 | 18:00–18:10 | P1 | Laptop | `build_splits.py` → fork's `validate_dataset.py` → `baseline.py` | "Valid." + `results/baseline.json` |
| 8 | 18:10–19:20 | P2 | Colab T4 | Notebook cells 1–3 (`MODEL_ALIAS='tiny'`), paste `colab_cell.py`, upload 3 files, cells 5→15, push adapter to HF | `run-evidence.zip` + `*.Q4_K_M.gguf` on laptop |
| 9 | 18:10–19:20 | P1 | Editor | README draft (What / Why / Dataset / Training), app tested on base `qwen3:0.6b` | Draft in repo |
| 10 | 19:20–19:50 | both | Laptop | `score_comparison.py`; `ollama create scam-sms`; `eval_ollama.py scam-sms`; 3–5 failure patterns | Before/after table + `q4_scores.json` |
| — | **19:50** | — | — | **Model frozen. No retraining.** | — |
| 11 | 19:50–20:20 | P2 | huggingface.co | Model repo (GGUF + Modelfile + adapter + card) + dataset repo (train/valid/test + rules) | Links open signed-out |
| 12 | 19:50–20:20 | P1 | Laptop | Fill results table, Run-locally, Before/after, What we learned; commit `results/` | README complete |
| 13 | 20:20–21:00 | P2 | Laptop + LinkedIn/X | Wi-Fi off, record 60–120 s video; post with @junaiddshaukat, Qwen Pakistan, #QwenLocalHackathon | Post plays in incognito |
| 14 | 20:20–21:00 | P1 | GitHub (fork) | `showcase/qwen-local-hackathon-2026/scam-sms-detector/model.yaml` + `README.md` | Files committed on a branch |
| 15 | 21:00–21:45 | P1 | GitHub | Open PR `Showcase: Scam SMS Detector` (template `showcase.md`); fix the automated check | **PR open**, check green |
| 16 | 21:45–22:15 | P1 | forms.gle/YXAUgFyoJ8TstaGeA | Form (PR link + post link); screenshots | **Submitted** |

Tip: open the PR as soon as step 14 has a valid `model.yaml` (even with a placeholder video link) and keep pushing to the same branch. Creation time is what counts.

## Fallbacks (re-timed)
| If by | Still not done | Do instead |
| --- | --- | --- |
| 17:15 | Generator returns nothing | Qwen Chat in the browser, fewer categories, aim for 400 rows |
| 18:30 | No Colab GPU | Kaggle T4 (Internet on); or ~250 rows, 1 epoch |
| 19:30 | GGUF export failed | Keep evidence ZIP, publish adapter, retry export on Kaggle |
| 20:00 | No fine-tuned model | `method: none`: base Qwen3 + our system prompt in Ollama; real test outputs + baseline |
| 21:15 | No video posted | 60 s raw screen capture, captions in post text |
| 22:30 | PR not open | Open it now with what exists; everything else is pushed later |

## Open items to settle
- Team members' names + GitHub usernames for `model.yaml` (only `habreh007` is in the draft).
- Is the laptop above the one used for the Ollama run and the video? If yes, `hardware_tested` = `Intel Core i5-1135G7 (11th gen), 16 GB RAM, CPU only, offline`.
- The example test line uses `0301-2345678`; change it to `03XX-XXXXXXX` in the file itself.
- `colab_cell.py` uses the notebook's `ROOT` and `config` variables; check they exist when the notebook is open (step 8).
- The project folder is inside OneDrive; if git hits file-lock errors, pause OneDrive sync for the day.
