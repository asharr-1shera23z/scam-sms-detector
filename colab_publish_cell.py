# ---- Paste into a NEW cell after "15. Download evidence and model" ----
# Needs a Colab Secret named HF_TOKEN (a Hugging Face WRITE token, "Notebook access" on).
# Uploads the adapter and the Q4_K_M GGUF to a PUBLIC Hugging Face model repo and
# downloads the GGUF to your laptop (the notebook's own download is off by default).
from google.colab import userdata, files
from huggingface_hub import HfApi

api = HfApi(token=userdata.get('HF_TOKEN'))
repo = api.whoami()['name'] + '/scam-sms-detector-qwen3-0.6b-gguf'
api.create_repo(repo, repo_type='model', exist_ok=True, private=False)

api.upload_folder(repo_id=repo, folder_path=str(OUTPUT / 'adapter'), path_in_repo='adapter',
                  ignore_patterns=['README.md'])
ggufs = sorted(p for p in OUTPUT.rglob('*.gguf') if 'Q4_K_M' in p.name.upper())
for p in ggufs:
    api.upload_file(repo_id=repo, path_or_fileobj=str(p), path_in_repo=p.name)
    print('uploaded', p.name, round(p.stat().st_size / 1e9, 2), 'GB')
print('Model page: https://huggingface.co/' + repo)

for p in ggufs:
    files.download(str(p))
