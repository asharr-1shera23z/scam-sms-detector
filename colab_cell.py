# ---- Paste into a NEW cell right after "3. Settings and recipe" in the starter notebook ----
# (In the Settings cell first change:  MODEL_ALIAS = 'tiny'   -> Qwen3-0.6B)
from google.colab import files
uploaded = files.upload()          # select train.jsonl, valid.jsonl, eval.jsonl together
own = ROOT.parent / 'scam-sms-data'
own.mkdir(exist_ok=True)
for name, data in uploaded.items():
    (own / name).write_bytes(data)
DATA_DIR = own
RECIPE = 'scam-sms'
config.update({'recipe': RECIPE, 'epochs': 2, 'batch_size': 8,
               'gradient_accumulation_steps': 2, 'max_seq_length': 512})
print(DATA_DIR, sorted(p.name for p in own.iterdir()), config)
# Then run "5. Load the model" through "15. Download evidence and model" in order.
