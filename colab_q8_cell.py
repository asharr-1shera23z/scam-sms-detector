# ---- Optional: paste into a NEW cell, only if the Colab session from training is still connected ----
# Exports an 8-bit GGUF to test whether Q4_K_M caused the accuracy drop on the laptop.
from google.colab import files
model.save_pretrained_gguf(str(OUTPUT / 'gguf_q8'), tokenizer, quantization_method='q8_0')
q8 = sorted(p for p in OUTPUT.rglob('*.gguf') if 'Q8_0' in p.name.upper())
assert q8, 'No Q8_0 GGUF found, check the export log.'
print(q8[0].name, round(q8[0].stat().st_size / 1e9, 2), 'GB')
files.download(str(q8[0]))
