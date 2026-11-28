"""Offline demo: paste an SMS, get a red / yellow / green verdict.
Run (Ollama open, Wi-Fi can be OFF):  python src/app.py   then open http://127.0.0.1:7860"""
import os
import sys
import time

import gradio as gr
import requests

sys.path.insert(0, os.path.dirname(__file__))
from common import SYSTEM, parse, mask_numbers  # noqa: E402

MODEL = os.environ.get("SCAM_MODEL", "scam-sms")
STYLE = {"scam": ("#c62828", "SCAM - do not reply, call or pay"),
         "suspicious": ("#f9a825", "SUSPICIOUS - be careful, verify first"),
         "safe": ("#2e7d32", "SAFE - looks like a normal message"),
         "invalid": ("#616161", "Could not read the model's answer")}


def check(sms):
    if not sms.strip():
        return "<p>Paste a message first.</p>"
    start = time.time()
    r = requests.post("http://localhost:11434/api/chat", timeout=300, json={
        "model": MODEL, "stream": False, "think": False, "keep_alive": "30m",
        "options": {"temperature": 0, "num_predict": 120, "num_thread": 4},
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": mask_numbers(sms)}]}).json()
    p = parse(r["message"]["content"])
    colour, title = STYLE[p["label"]]
    return (f"<div style='background:{colour};color:white;padding:24px;border-radius:12px'>"
            f"<h2 style='margin:0'>{title}</h2>"
            f"<p style='font-size:18px'><b>Type:</b> {p['type']}<br><b>Why:</b> {p['reason']}</p>"
            f"<small>Answered in {time.time() - start:.1f}s on this laptop, offline</small></div>")


demo = gr.Interface(
    fn=check,
    inputs=gr.Textbox(lines=5, label="Paste the SMS"),
    outputs=gr.HTML(label="Verdict"),
    title="Scam SMS Detector - Pakistan (offline)",
    description="Fine-tuned Qwen3-0.6B running on this laptop's CPU through Ollama. No internet needed.",
    examples=[["Mubarak ho! Aapka BISP 8171 se 25000 ka inaam nikla hai. Is number pe call karein 03001234567"],
              ["Your OTP for HBL login is 482913. Do not share it with anyone, including bank staff."],
              ["Ammi kal shaam ko khana hamare ghar pe hai, Ayesha ko bhi le aana"]],
)

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1")
