# Qwen Local Hackathon 2026: full context

Collected on 28 Nov 2026 from the kickoff deck, the organiser's WhatsApp announcements and the starter repo
`github.com/junaiddshaukat/finetune-anywhere`.

## 1. The event
- Organiser: **Qwen Pakistan**, hosted by **Muhammad Junaid** (GitHub `junaiddshaukat`, Qwen Ambassador). Community-run, not official Alibaba.
- Online, free, solo or teams of up to 3. 350+ registered.
- Kickoff Mon 23 Nov · build Tue 24 – Fri 27 · **submissions close Sat 28 Nov 23:59 PKT (18:59 UTC)** · results Sun 29 Nov – 1 Dec.
- Event page: https://luma.com/zymwkh7c
- The challenge: **fine-tune a small Qwen model, quantize it (4 or 8 bit), run it locally** (Ollama, llama.cpp, LM Studio, MLX).
  Doing at least one of the three counts; fine-tuning is optional, but if you fine-tune you must publish the model and real before/after.

## 2. Judging (4 criteria, 25% each)
| Criterion | Evidence judges want |
| --- | --- |
| Usefulness | Solves a real problem for someone |
| Proof it helped | Clear base-vs-tuned results on held-out examples the model never saw |
| Runs locally | Quantized, runs on a normal laptop or free GPU, hardware stated |
| Demo and write-up | Clear video + instructions another person can follow |

## 3. Rules
- Use a Qwen model and respect its licence (Qwen3 = Apache-2.0).
- Use data you're allowed to use: your own, open-licensed (MIT, Apache, CC-BY), or carefully reviewed synthetic. No private/personal data.
- Show real results only, including what still fails.
- Winners need a **ModelScope** account to receive rewards (Qwen API credits, Qwen swag, showcase feature).
- Organiser's advice: use Qwen3 0.6B / 1.7B / 4B (27B is too big for free GPUs). A GGUF is for running, not training:
  train the normal model, export GGUF at the end. You need GitHub + Hugging Face or ModelScope to submit.

## 4. Submission = all three, or it doesn't count
1. **Pull request** to `junaiddshaukat/finetune-anywhere`:
   - Fork the repo. Copy `showcase/_template/` to `showcase/qwen-local-hackathon-2026/<slug>/`.
   - Fill `model.yaml` and `README.md`. Open the PR to `main`, title `Showcase: <Project Name>`, showcase template (`?template=showcase.md`).
   - One PR = one entry folder only. No model weights. No file over 5 MB. HTTPS links only.
   - An automated check validates the YAML and comments on the PR; fix errors on the same branch. A URL warning is not a rejection.
   - No terminal needed: on GitHub use Add file → Create new file and type the full path.
2. **Demo post**: 1–3 min video posted publicly on LinkedIn or X. Tag **@junaiddshaukat** and **Qwen Pakistan**
   (https://www.linkedin.com/company/qwenpakistan) and use **#QwenLocalHackathon**. Post link goes in `demo_video`.
3. **Form**: https://forms.gle/YXAUgFyoJ8TstaGeA (one person per team; PR link + demo post link).

## 5. model.yaml schema (from `schema/model.schema.json`; `additionalProperties: false`)
| Field | Rule |
| --- | --- |
| project_name | string, required |
| slug | `^[a-z0-9]+(-[a-z0-9]+)*$`, max 80, **must equal the folder name** |
| event | must equal parent folder: `qwen-local-hackathon-2026` |
| members | list of `{name, github}`; github = valid GitHub username |
| one_liner | 1–120 characters |
| base_model | string, required |
| training_tool / training_platform / method | e.g. `unsloth` / `colab` / `lora`; all `none` if not fine-tuned |
| dataset | `{description, size (int), link ("" or https)}` |
| model_link | `""` or `https://huggingface.co/...` or `https://modelscope.cn/...` (required if fine-tuned) |
| quantization | e.g. `Q4_K_M GGUF` |
| runtime | e.g. `Ollama` |
| hardware_tested | required, e.g. `Intel Core i5-8250U, 8 GB RAM, CPU only` |
| demo_video | https link to the LinkedIn/X post |
| repo_link | https link to our project repo |
| before_after | `{prompt, base_output, finetuned_output}`, real outputs from the same held-out prompt |

## 6. Showcase README sections (template)
What it does · Why we built it · Dataset (source, licence, count, review, split, link) · Training (tool, platform,
exact base revision, method, hyperparameters, versions, hardware, training time) · Run it locally (full commands,
runtime, quantization, RAM, context length, system prompt) · Before and after (same held-out prompt, base vs tuned,
how judged, one failure) · What we learned · Team (names, GitHub, credits).

## 7. Starter repo: finetune-anywhere
- Paths by hardware: `paths/colab`, `paths/kaggle` (Unsloth), `paths/nvidia-gpu`, `paths/apple-silicon` (MLX-LM),
  `paths/cpu-only` (cloud training + Ollama/llama.cpp), `paths/cloud-gpu`.
- Guides: `guides/00-start-here` … `02-make-a-dataset`, `03-train`, `04-evaluate`, `05-quantize`, `06-run-locally`, `07-share-your-model`, `faq`.
- Model registry `configs/models.yaml`: `tiny` = Qwen/Qwen3-0.6B, `starter` = Qwen/Qwen3-1.7B (default), `larger` = Qwen/Qwen3-4B.
  Revisions are pinned. Qwen3.5-0.8B/2B/4B are listed as multimodal and **not selectable**.
- Demo result: JSON-extractor recipe, Qwen3-1.7B, 40 train examples, ~80 s on a Colab T4, 2/10 → 7/10 exact matches, 4.5 GB peak GPU.
- Dataset format: chat JSONL, `{"messages":[system?, user, assistant]}` ending with an assistant turn.
  Validator: `scripts/validate_dataset.py` (JSON, roles, duplicates, cross-split prompt leakage; `--tokenizer tiny --max-tokens 512` for real token counts).
- Memory calculator: `scripts/memory_calc.py --params --bits --context --train`.

### Colab notebook `paths/colab/finetune_unsloth_colab.ipynb` (cells)
1 check GPU · 2 install Unsloth (restart if asked) · 3 settings (`RECIPE`, `MODEL_ALIAS`, `DATA_DIR`, `config`) ·
4 optional Drive backup · 5 load model (4-bit) · 6 apply LoRA (r16, all attn+MLP projections) · 7 chat template
(non-thinking saved) · 8 load + validate data (train/valid/eval) · 9 record **base answers** on eval ·
10 train (SFTTrainer, eval each epoch) · 11 test one prompt · 12 evaluate all eval prompts → `records`
(`messages, reference, base_output, finetuned_output`) · 13 save adapter + evidence (`run.json`, `comparison.json`,
`comparison.md`, `training-log.json`) · 14 export **Q4_K_M GGUF** (`model.save_pretrained_gguf`) ·
15 download evidence ZIP + model · 16 optional own-data upload helper.
Our shortcut: run 1–3 with `MODEL_ALIAS='tiny'`, paste `colab_cell.py` as a new cell, then run 5 → 15.

### Run locally (guide 06)
```
FROM ./<file>.Q4_K_M.gguf
PARAMETER temperature 0
PARAMETER num_ctx 1024
PARAMETER stop "<|im_end|>"
PARAMETER stop "<|im_start|>"
```
`ollama create scam-sms -f Modelfile` · `ollama run scam-sms` · `ollama show scam-sms --modelfile` to confirm the template.
Don't hand-write a chat template; Ollama imports it from the GGUF.

## 8. Useful links (from the organiser)
- Qwen models: https://huggingface.co/Qwen · https://modelscope.cn/organization/qwen · https://ollama.com/library/qwen3
- Datasets: https://huggingface.co/datasets · https://modelscope.cn/datasets (check licence)
- Tools: Unsloth docs https://unsloth.ai/docs · notebooks https://github.com/unslothai/notebooks ·
  LLaMA-Factory https://github.com/hiyouga/LLaMA-Factory · MLX-LM https://github.com/ml-explore/mlx-lm ·
  llama.cpp https://github.com/ggml-org/llama.cpp · TRL https://huggingface.co/docs/trl
- Learn: https://huggingface.co/learn/llm-course
- Help: Qwen Pakistan WhatsApp group (send what you ran, the error, your setup) · GitHub Discussions on the repo.

## 9. Organiser troubleshooting tips
- Expired HF token → delete it or create a new Read token. "Connection reset" = network drop, retry.
- Slow Hugging Face → switch the download source to ModelScope.
- Colab GPUs aren't guaranteed on Saturday night; use Kaggle as backup.

## 10. Teacher model for synthetic data
Any OpenAI-compatible Qwen endpoint. ModelScope API-Inference (base URL shown on the model's API-Inference tab,
usually `https://api-inference.modelscope.cn/v1`, key = ModelScope access token) or Alibaba Cloud Model Studio
(DashScope). Fallback: Qwen Chat (chat.qwen.ai) in the browser. Record the exact model id and date in the README.
