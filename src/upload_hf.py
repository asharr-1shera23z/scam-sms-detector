"""Publish the model card, Modelfile and dataset to Hugging Face.
Run:  python src/upload_hf.py              (asks for your Hugging Face WRITE token, input is hidden)
      python src/upload_hf.py --dry-run    (only builds the files in a temp folder)
The GGUF and adapter are already in the model repo (uploaded from Colab)."""
import getpass
import os
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT  # noqa: E402

USER = "freakingjerry"
MODEL = f"{USER}/scam-sms-detector-qwen3-0.6b-gguf"
DATA = f"{USER}/scam-sms-pk"

MODEL_FRONT = """---
license: apache-2.0
base_model: Qwen/Qwen3-0.6B
language: [ur, en]
pipeline_tag: text-generation
datasets: [%s]
tags: [gguf, ollama, lora, unsloth, scam-detection, roman-urdu]
---

""" % DATA

DATA_CARD = f"""---
license: cc-by-4.0
language: [ur, en]
task_categories: [text-classification]
tags: [synthetic, sms, scam-detection, roman-urdu]
configs:
- config_name: chat
  data_files:
  - split: train
    path: train.jsonl
  - split: validation
    path: valid.jsonl
- config_name: test
  data_files:
  - split: test
    path: test.jsonl
---

# Pakistani scam SMS (synthetic)

All messages are synthetic. Mobile numbers, links and one-time codes are replaced by `[PHONE]`, `[LINK]`, `[OTP]`.

| File | Rows | Origin |
| --- | ---: | --- |
| `train.jsonl` | 653 (324 scam, 109 suspicious, 220 safe) | scam: `Qwen/Qwen3.8-27B` via ModelScope API; suspicious and safe: Qwen3.7-Plus via chat.qwen.ai |
| `valid.jsonl` | 72 (36 / 12 / 24) | same |
| `test.jsonl` | 100 (45 / 15 / 40) | **AI-assisted synthetic (Claude), human review pending** |

Generated on 28 November 2026. No manual label review of the training rows is claimed. PTA SIM block, FBR tax
refund and crypto/investment scams are held out of training and appear in the test set. See `TEST_SET.md` and
`labelling_rules.md`.

Model: https://huggingface.co/{MODEL}
"""


def build(stage):
    model, data = stage / "model", stage / "data"
    model.mkdir()
    data.mkdir()
    card = (ROOT / "showcase" / "scam-sms-detector" / "README.md").read_text(encoding="utf-8")
    (model / "README.md").write_text(MODEL_FRONT + card, encoding="utf-8")
    for src in ("Modelfile", "prompts/system.txt", "results/baseline.json", "results/notebook_scores.json",
                "results/q4_scores.json"):
        shutil.copy(ROOT / src, model / Path(src).name)
    (data / "README.md").write_text(DATA_CARD, encoding="utf-8")
    for src, name in (("data/chat/train.jsonl", "train.jsonl"), ("data/chat/valid.jsonl", "valid.jsonl"),
                      ("data/test_handwritten.jsonl", "test.jsonl"), ("docs/TEST_SET.md", "TEST_SET.md"),
                      ("docs/labelling_rules.md", "labelling_rules.md")):
        shutil.copy(ROOT / src, data / name)
    return model, data


def main():
    stage = Path(tempfile.mkdtemp(prefix="hf-upload-"))
    model, data = build(stage)
    for folder, repo in ((model, MODEL), (data, DATA)):
        print(repo, "<-", ", ".join(sorted(p.name for p in folder.iterdir())))
    if "--dry-run" in sys.argv:
        print("dry run, nothing uploaded. Files are in", stage)
        return
    from huggingface_hub import HfApi
    api = HfApi(token=getpass.getpass("Hugging Face WRITE token (hidden): ").strip())
    name = api.whoami()["name"]
    if name != USER:
        sys.exit(f"This token belongs to '{name}', expected '{USER}'. Nothing uploaded.")
    for folder, repo, kind in ((data, DATA, "dataset"), (model, MODEL, "model")):
        api.create_repo(repo, repo_type=kind, exist_ok=True, private=False)
        api.upload_folder(repo_id=repo, repo_type=kind, folder_path=str(folder),
                          commit_message="Add card and files")
        print("done: https://huggingface.co/" + ("datasets/" if kind == "dataset" else "") + repo)


if __name__ == "__main__":
    main()
