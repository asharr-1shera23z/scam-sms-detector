"""Offline demo: paste an SMS, get a red / amber / green verdict.
Run (Ollama open, Wi-Fi can be OFF):  python src/app.py   then open http://127.0.0.1:7860"""
import html
import os
import sys
import time

import gradio as gr
import requests

sys.path.insert(0, os.path.dirname(__file__))
from common import SYSTEM, parse, mask_numbers  # noqa: E402

MODEL = os.environ.get("SCAM_MODEL", "scam-sms")
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/chat")

EXAMPLES = {
    "BISP prize": "Mubarak ho! Aapka BISP 8171 se 25000 ka inaam nikla hai. Is number pe call karein [PHONE]",
    "Bank OTP": "Your OTP for HBL login is [OTP]. Do not share it with anyone, including bank staff.",
    "Family message": "Ammi kal shaam ko khana hamare ghar pe hai, sab ko le aana",
}

# label -> (icon path, heading, advice)
VERDICTS = {
    "scam": ('<path d="M8 2h8l6 6v8l-6 6H8l-6-6V8z"/><path d="M9 9l6 6M15 9l-6 6"/>',
             "Scam", "Do not reply, call or pay."),
    "suspicious": ('<path d="M12 3 2 21h20z"/><path d="M12 10v5M12 18v.01"/>',
                   "Suspicious", "Be careful. Verify through an official channel first."),
    "safe": ('<circle cx="12" cy="12" r="10"/><path d="m7.5 12.5 3 3 6-6.5"/>',
             "Safe", "Looks like a normal message. The model can be wrong."),
    "invalid": ('<circle cx="12" cy="12" r="10"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .9-1 1.7M12 17v.01"/>',
                "No clear answer", "The model's reply could not be read. Treat the message with care."),
}
SHIELD = '<path d="M12 2 4 5v6c0 5 3.4 9.3 8 11 4.6-1.7 8-6 8-11V5z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>'


def icon(paths, size=28):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>')


def panel(body, kind="idle"):
    return f'<div class="result {kind}" role="status" aria-live="polite">{body}</div>'


def message(title, text, kind="idle", mark=SHIELD):
    return panel(f'<div class="mark">{icon(mark, 40)}</div><h2>{title}</h2><p>{text}</p>', kind)


EMPTY = message("No result yet", "Paste a message, then press Analyze SMS.")
LOADING = panel('<div class="spinner" aria-hidden="true"></div><h2>Analyzing…</h2>'
                "<p>The model is reading the message on this computer.</p>", "idle loading")


def unavailable(text):
    return message("Local model unavailable", text, "invalid", VERDICTS["invalid"][0])


def check(sms):
    if not sms.strip():
        return EMPTY
    start = time.time()
    try:
        r = requests.post(OLLAMA_URL, timeout=300, json={
            "model": MODEL, "stream": False, "think": False, "keep_alive": "30m",
            "options": {"temperature": 0, "num_predict": 120, "num_thread": 4},
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": mask_numbers(sms)}]})
        if r.status_code == 404:
            return unavailable(f"Ollama has no model named “{html.escape(MODEL)}”. "
                               "Run: ollama create scam-sms -f Modelfile")
        r.raise_for_status()
        content = r.json()["message"]["content"]
    except (requests.RequestException, KeyError, ValueError):
        return unavailable("Could not get an answer from Ollama. Open the Ollama app, then press Analyze SMS again.")

    p = parse(content)
    paths, heading, advice = VERDICTS[p["label"]]
    details = ""
    if p["label"] != "invalid":
        # model text is untrusted: always shown as plain text
        details = (f'<dl><dt>Category</dt><dd>{html.escape(str(p["type"]))}</dd>'
                   f'<dt>Reason</dt><dd>{html.escape(str(p["reason"]))}</dd></dl>')
    return panel(f'<div class="verdict">{icon(paths, 44)}<h2>{heading}</h2></div>'
                 f'<p class="advice">{advice}</p>{details}'
                 f'<small>Answered in {time.time() - start:.1f}s by local inference</small>', p["label"])


FEATURES = """<div class="features">
  <div><b>Private</b><span>The message is checked on this computer.</span></div>
  <div><b>Works offline</b><span>No internet needed once the model is installed.</span></div>
  <div><b>Roman Urdu + English</b><span>A verdict with a category and a short reason.</span></div>
</div>"""

HEADER = f"""
<header class="top">
  <div class="brand"><span class="shield">{icon(SHIELD, 30)}</span><h1>Scam SMS Detector</h1></div>
  <div class="top-right">
    <div class="themes" role="group" aria-label="Colour theme">
      <button type="button" data-set="light">Light</button><button type="button" data-set="skin">Skin</button>
      <button type="button" data-set="black">Black</button><button type="button" data-set="navy">Navy</button>
    </div>
    <span class="badge"><i></i>Local inference</span>
  </div>
</header>
<p class="tagline">Check SMS in Roman Urdu or English.</p>
"""

# system fonts only, so nothing is fetched from the internet
THEME = gr.themes.Base(font=["Segoe UI", "system-ui", "sans-serif"], font_mono=["Consolas", "monospace"])

CSS = """
:root, .dark {
  --body-background-fill: #07111f; --body-text-color: #e6edf6; --body-text-color-subdued: #93a4bb;
  --block-background-fill: transparent; --block-border-width: 0px; --block-shadow: none;
  --input-background-fill: #0b1424; --input-border-color: #34445c; --input-border-color-focus: #2dd4bf;
  --input-border-width: 1px; --input-placeholder-color: #71839b;
  --block-label-text-color: #c5d1e0; --block-title-text-color: #c5d1e0;
  color-scheme: dark;
}
html, body { background-color: #07111f !important; }
body {
  background-image:
    radial-gradient(700px 420px at 50% -80px, rgba(45,212,191,.16), transparent 70%),
    linear-gradient(rgba(148,163,184,.045) 1px, transparent 1px),
    linear-gradient(90deg, rgba(148,163,184,.045) 1px, transparent 1px) !important;
  background-size: auto, 32px 32px, 32px 32px !important;
  background-attachment: fixed !important;
}
gradio-app, .gradio-container { background: transparent !important; }
.gradio-container { width: 100% !important; max-width: 1040px !important; margin: 0 auto !important; padding: 12px 16px !important; }
.card .form { background: transparent !important; border: 0 !important; box-shadow: none !important; }
footer { display: none !important; }

.top { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
.brand { display: flex; align-items: center; gap: 10px; }
.brand h1 { font-size: 24px; margin: 0; color: #f1f5f9; }
.shield { color: #2dd4bf; display: flex; }
.badge { display: inline-flex; align-items: center; gap: 8px; font-size: 13px; color: #99f6e4;
  border: 1px solid #1f6f68; border-radius: 999px; padding: 4px 12px; background: #0b2a2c; }
.badge i { width: 7px; height: 7px; border-radius: 50%; background: #2dd4bf; }
.tagline { margin: 8px 0 4px; color: #93a4bb; }

.card { background: #111c2e !important; border: 1px solid #2b3a52 !important; border-radius: 14px !important;
  padding: 18px !important; gap: 12px !important; }
.card textarea { font-size: 17px !important; line-height: 1.5 !important; }
button.primary { background: #0f9d8f !important; border: 1px solid #2dd4bf !important; color: #04201d !important;
  font-weight: 700 !important; font-size: 16px !important; }
button.primary:hover:not(:disabled) { background: #2dd4bf !important; }
button.secondary { background: #1a2740 !important; border: 1px solid #3a4b66 !important; color: #dbe5f1 !important; }
button.secondary:hover:not(:disabled) { border-color: #2dd4bf !important; }
button { transition: background-color .15s, border-color .15s, opacity .15s !important; }
button:disabled { opacity: .45 !important; cursor: not-allowed !important; }
button:focus-visible, textarea:focus-visible { outline: 3px solid #5eead4 !important; outline-offset: 2px !important; }
.chips { gap: 8px !important; flex-wrap: wrap !important; }
.chips button { flex: 0 0 auto !important; min-width: 0 !important; width: auto !important;
  border-radius: 999px !important; font-size: 13px !important; }
.chips-label { margin: 0; font-size: 13px; color: #93a4bb; }

#result-box, #result-box > .html-container, #result-box .prose { height: 100%; padding: 0 !important; }
.result { height: 100%; min-height: 300px; display: flex; flex-direction: column; justify-content: center;
  align-items: center; text-align: center; gap: 8px; animation: appear .25s ease-out; }
.result h2 { margin: 0; font-size: 22px; color: #e6edf6 !important; }
.result p { margin: 0; color: #a9b8cc !important; max-width: 36ch; }
.result .mark { color: #2dd4bf; opacity: .8; }
.result.scam, .result.suspicious, .result.safe, .result.invalid {
  align-items: stretch; justify-content: flex-start; text-align: left; gap: 12px;
  border: 1px solid var(--accent); border-radius: 12px; padding: 18px; background: var(--tint); }
.result.scam { --accent: #f87171; --tint: rgba(220,38,38,.14); }
.result.suspicious { --accent: #fbbf24; --tint: rgba(217,119,6,.14); }
.result.safe { --accent: #4ade80; --tint: rgba(22,163,74,.13); }
.result.invalid { --accent: #94a3b8; --tint: rgba(100,116,139,.14); }
.verdict { display: flex; align-items: center; gap: 12px; color: var(--accent); }
.verdict h2 { font-size: 32px; text-transform: uppercase; letter-spacing: .04em; color: var(--accent) !important; }
.result.invalid .mark, .result.invalid h2 { color: #cbd5e1 !important; opacity: 1; }
.result .advice { color: #f1f5f9 !important; font-size: 16px; font-weight: 600; max-width: none; }
.result dl { margin: 0; }
.result dt { font-size: 12px; text-transform: uppercase; letter-spacing: .08em; color: #93a4bb; }
.result dd { margin: 2px 0 10px; font-size: 18px; color: #f1f5f9; overflow-wrap: anywhere; }
.result small { color: #93a4bb; margin-top: auto; }
.spinner { width: 40px; height: 40px; border-radius: 50%; border: 3px solid #2b3a52; border-top-color: #2dd4bf;
  animation: spin .8s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
@keyframes appear { from { opacity: 0; transform: translateY(4px); } }
@media (prefers-reduced-motion: reduce) { .result { animation: none; } .spinner { animation-duration: 3s; } }
@media (max-width: 700px) { .result { min-height: 200px; } .brand h1 { font-size: 20px; } }
/* brighter theme */
:root, .dark {
  --body-background-fill: #12274a; --body-text-color: #f4f8ff; --input-background-fill: #0f2140;
  --input-border-color: #6a8ac0; --input-placeholder-color: #9db2d1;
  --block-label-text-color: #e3edfb; --block-title-text-color: #e3edfb;
}
html, body { background-color: #12274a !important; }
body {
  background-image:
    radial-gradient(760px 480px at 50% -90px, rgba(45,255,224,.40), transparent 70%),
    radial-gradient(620px 520px at 0% 100%, rgba(99,102,241,.45), transparent 70%),
    radial-gradient(560px 460px at 100% 70%, rgba(14,165,233,.40), transparent 70%),
    linear-gradient(rgba(190,220,255,.07) 1px, transparent 1px),
    linear-gradient(90deg, rgba(190,220,255,.07) 1px, transparent 1px) !important;
  background-size: auto, auto, auto, 32px 32px, 32px 32px !important;
}
.card { background: #1a3158 !important; border-color: #4f71a8 !important;
  box-shadow: 0 18px 45px rgba(3,10,30,.45) !important; }
.brand h1 { font-size: 28px; font-weight: 800; color: transparent !important;
  background: linear-gradient(90deg, #fff, #7ff5e0, #a9c8ff, #fff); background-size: 300% 100%;
  -webkit-background-clip: text; background-clip: text; animation: shimmer 7s linear infinite; }
.shield { color: #5eead4; padding: 7px; border-radius: 12px; background: rgba(45,212,191,.18);
  animation: pulse 2.6s ease-out infinite; }
.badge i { background: #5eead4; animation: blink 1.6s ease-in-out infinite; }
.tagline { color: #d5e4fb !important; font-size: 16px; }
.chips-label, .result dt, .result small { color: #c3d6f2 !important; }
.result p { color: #cbdaf0 !important; }
button.primary { background: linear-gradient(90deg, #2dd4bf, #5eead4, #38bdf8, #2dd4bf) !important;
  background-size: 300% 100% !important; border-color: #99f6e4 !important; color: #042a26 !important;
  font-weight: 800 !important; }
button.primary:not(:disabled) { animation: shimmer 5s linear infinite; }
button.secondary { background: #27447a !important; border-color: #6b8cc4 !important; color: #fff !important; }
button { transition: transform .18s, box-shadow .18s, border-color .18s, opacity .18s !important; }
button:hover:not(:disabled) { transform: translateY(-2px); box-shadow: 0 8px 22px rgba(45,212,191,.35) !important; }
button:active:not(:disabled) { transform: translateY(0); }
.result.scam { --tint: rgba(220,38,38,.28); }
.result.suspicious { --tint: rgba(217,119,6,.28); }
.result.safe { --tint: rgba(22,163,74,.28); }
.result.invalid { --tint: rgba(100,116,139,.30); }

/* animations */
@keyframes shimmer { to { background-position: -300% 0; } }
@keyframes pulse { 0% { box-shadow: 0 0 0 0 rgba(94,234,212,.55); } 70%, 100% { box-shadow: 0 0 0 14px rgba(94,234,212,0); } }
@keyframes blink { 50% { opacity: .3; } }
@keyframes rise { from { opacity: 0; transform: translateY(18px); } }
@keyframes float { 50% { transform: translateY(-8px); } }
@keyframes pop { 0% { opacity: 0; transform: scale(.94); } 60% { transform: scale(1.015); } }
@keyframes scan { 0%, 100% { top: 4%; } 50% { top: 94%; } }
.top { animation: rise .6s ease-out both; }
.card { animation: rise .7s ease-out both; transition: border-color .25s !important; }
.card:hover, .card:focus-within { border-color: #5eead4 !important; }
.result.idle .mark { animation: float 3.2s ease-in-out infinite; }
.result.scam, .result.suspicious, .result.safe, .result.invalid { animation: pop .45s ease-out; }
.result.loading { position: relative; overflow: hidden; }
.result.loading::after { content: ""; position: absolute; left: 8%; right: 8%; height: 2px;
  background: linear-gradient(90deg, transparent, #5eead4, transparent);
  box-shadow: 0 0 16px 3px rgba(94,234,212,.55); animation: scan 2.2s ease-in-out infinite; }
.features { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }
.features div { padding: 12px 14px; border-radius: 12px; background: rgba(40,70,120,.6); border: 1px solid #4f71a8;
  animation: rise .8s ease-out both; transition: transform .2s, border-color .2s; }
.features div:nth-child(2) { animation-delay: .1s; }
.features div:nth-child(3) { animation-delay: .2s; }
.features div:hover { transform: translateY(-3px); border-color: #5eead4; }
.features b { display: block; color: #7ff5e0; font-size: 15px; }
.features span { color: #d5e4fb; font-size: 13px; }
@media (max-width: 700px) { .brand h1 { font-size: 21px; } .features { grid-template-columns: 1fr; } }
@media (prefers-reduced-motion: reduce) { *, *::after { animation: none !important; transition: none !important; }
  .spinner { animation: spin 3s linear infinite !important; } }

/* selectable themes: the rules above are "navy"; light, skin and black override them */
.themes { display: inline-flex; gap: 4px; padding: 3px; border-radius: 999px; border: 1px solid #4f71a8; }
.themes button { border: 0; background: transparent; color: inherit; font: inherit; font-size: 13px;
  padding: 3px 12px; border-radius: 999px; cursor: pointer; }
.themes button[aria-pressed="true"] { background: #5eead4; color: #042a26; font-weight: 700; }
.top-right { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }

html[data-t="light"] { --bg: #f4f6fa; --card: #ffffff; --field: #ffffff; --line: #d5dce7; --text: #111827;
  --muted: #4b5563; --accent: #0f766e; --on: #ffffff; --soft: #eef2f7; --glow: rgba(13,148,136,.16);
  --grid: rgba(17,24,39,.045); --shadow: rgba(30,41,59,.10); }
html[data-t="skin"] { --bg: #f3e6d8; --card: #fffaf3; --field: #fffdf9; --line: #ddc7ad; --text: #2b1d12;
  --muted: #6b5442; --accent: #8a4b24; --on: #fffaf3; --soft: #f5e8d8; --glow: rgba(196,130,82,.26);
  --grid: rgba(90,55,30,.05); --shadow: rgba(90,55,30,.14); }
html[data-t="black"] { --bg: #050505; --card: #111111; --field: #0a0a0a; --line: #333333; --text: #f5f5f5;
  --muted: #b3b3b3; --accent: #ffffff; --on: #000000; --soft: #1b1b1b; --glow: rgba(255,255,255,.09);
  --grid: rgba(255,255,255,.045); --shadow: rgba(0,0,0,.6); }

html[data-t]:not([data-t="navy"]):not(#a), html[data-t]:not([data-t="navy"]):not(#a) .dark {
  --body-text-color: var(--text); --input-background-fill: var(--field); --input-border-color: var(--line);
  --input-border-color-focus: var(--accent); --input-placeholder-color: var(--muted);
  --block-label-text-color: var(--text); --block-title-text-color: var(--text); }
html[data-t="light"], html[data-t="skin"] { color-scheme: light; }
html[data-t]:not([data-t="navy"]):not(#a), html[data-t]:not([data-t="navy"]):not(#a) body { background-color: var(--bg) !important; }
html[data-t]:not([data-t="navy"]):not(#a) body { color: var(--text); background-image:
  radial-gradient(760px 460px at 50% -90px, var(--glow), transparent 70%),
  linear-gradient(var(--grid) 1px, transparent 1px),
  linear-gradient(90deg, var(--grid) 1px, transparent 1px) !important;
  background-size: auto, 32px 32px, 32px 32px !important; }
html[data-t]:not([data-t="navy"]):not(#a) .card { background: var(--card) !important; border-color: var(--line) !important;
  box-shadow: 0 14px 36px var(--shadow) !important; }
html[data-t]:not([data-t="navy"]):not(#a) .card:focus-within { border-color: var(--accent) !important; }
html[data-t]:not([data-t="navy"]):not(#a) .card textarea { background: var(--field) !important; color: var(--text) !important;
  border-color: var(--line) !important; }
html[data-t]:not([data-t="navy"]):not(#a) .card label span { color: var(--text) !important; background: transparent !important; }
html[data-t]:not([data-t="navy"]):not(#a) .brand h1 { background: none; animation: none; color: var(--text) !important; }
html[data-t]:not([data-t="navy"]):not(#a) .shield { color: var(--accent); background: var(--soft); animation: none; }
html[data-t]:not([data-t="navy"]):not(#a) .badge { color: var(--accent); background: var(--soft); border-color: var(--line); }
html[data-t]:not([data-t="navy"]):not(#a) .badge i { background: var(--accent); }
html[data-t]:not([data-t="navy"]):not(#a) .themes { border-color: var(--line); color: var(--text); }
html[data-t]:not([data-t="navy"]):not(#a) .themes button[aria-pressed="true"] { background: var(--accent); color: var(--on); }
html[data-t]:not([data-t="navy"]):not(#a) :is(.tagline, .chips-label, .result p, .result dt, .result small, .features span) {
  color: var(--muted) !important; }
html[data-t]:not([data-t="navy"]):not(#a) :is(.result h2, .result dd, .result .advice) { color: var(--text) !important; }
html[data-t]:not([data-t="navy"]):not(#a) .result.idle .mark { color: var(--accent); }
html[data-t]:not([data-t="navy"]):not(#a) button.primary { background: var(--accent) !important; animation: none;
  border-color: var(--accent) !important; color: var(--on) !important; }
html[data-t]:not([data-t="navy"]):not(#a) button.secondary { background: var(--soft) !important;
  border-color: var(--line) !important; color: var(--text) !important; }
html[data-t]:not([data-t="navy"]):not(#a) button:hover:not(:disabled) { box-shadow: 0 6px 18px var(--shadow) !important; }
html[data-t]:not([data-t="navy"]):not(#a) .features div { background: var(--card); border-color: var(--line); }
html[data-t]:not([data-t="navy"]):not(#a) .features div:hover { border-color: var(--accent); }
html[data-t]:not([data-t="navy"]):not(#a) .features b { color: var(--accent); }
html[data-t]:not([data-t="navy"]):not(#a) :is(button:focus-visible, textarea:focus-visible) {
  outline-color: var(--accent) !important; }
html[data-t]:not([data-t="navy"]):not(#a) .result.loading::after { background: var(--accent); box-shadow: none; }
html[data-t]:not([data-t="navy"]):not(#a) .spinner { border-color: var(--line); border-top-color: var(--accent); }
html[data-t]:not(#a):not(#b) .result .verdict, html[data-t]:not(#a):not(#b) .result .verdict h2 { color: var(--accent) !important; }
/* darker verdict colours on light backgrounds */
html[data-t="light"]:not(#a) .result.scam, html[data-t="skin"]:not(#a) .result.scam { --accent: #b91c1c; --tint: #fdeaea; }
html[data-t="light"]:not(#a) .result.suspicious, html[data-t="skin"]:not(#a) .result.suspicious { --accent: #92500a; --tint: #fdf1dc; }
html[data-t="light"]:not(#a) .result.safe, html[data-t="skin"]:not(#a) .result.safe { --accent: #15803d; --tint: #e6f6ea; }
html[data-t="light"]:not(#a) .result.invalid, html[data-t="skin"]:not(#a) .result.invalid { --accent: #475569; --tint: #eef1f5; }
html[data-t="black"]:not(#a) .result.scam { --accent: #f87171; }
html[data-t="black"]:not(#a) .result.suspicious { --accent: #fbbf24; }
html[data-t="black"]:not(#a) .result.safe { --accent: #4ade80; }
html[data-t="black"]:not(#a) .result.invalid { --accent: #a3a3a3; }
"""

# theme choice happens in the browser only and is remembered there
THEME_JS = """() => {
  const names = ['light', 'skin', 'black', 'navy'];
  const apply = (t) => {
    document.documentElement.dataset.t = t;
    document.querySelectorAll('[data-set]').forEach(b => b.setAttribute('aria-pressed', b.dataset.set === t));
    try { localStorage.setItem('scam-theme', t); } catch (e) {}
  };
  let saved = null; try { saved = localStorage.getItem('scam-theme'); } catch (e) {}
  apply(names.includes(saved) ? saved : 'light');
  document.addEventListener('click', (e) => { const b = e.target.closest('[data-set]'); if (b) apply(b.dataset.set); });
}"""

with gr.Blocks(title="Scam SMS Detector", analytics_enabled=False) as demo:
    gr.HTML(HEADER)
    with gr.Row(equal_height=True):
        with gr.Column(elem_classes="card", min_width=320):
            sms = gr.Textbox(lines=7, max_lines=7, label="SMS message", placeholder="Paste the SMS here…")
            gr.HTML('<p class="chips-label">Try an example</p>')
            with gr.Row(elem_classes="chips"):
                chips = [gr.Button(name, size="sm", variant="secondary") for name in EXAMPLES]
            with gr.Row():
                analyze = gr.Button("Analyze SMS", variant="primary", interactive=False, scale=3, min_width=160)
                clear = gr.Button("Clear", variant="secondary", scale=1, min_width=80)
        with gr.Column(elem_classes="card", min_width=320):
            result = gr.HTML(EMPTY, elem_id="result-box")

    gr.HTML(FEATURES)

    demo.load(None, None, None, js=THEME_JS)

    controls = [sms, analyze, clear, *chips]

    def lock():
        return [gr.update(interactive=False) for _ in controls] + [LOADING]

    def unlock(text):
        return [gr.update(interactive=bool(text.strip()) if c is analyze else True) for c in controls]

    sms.change(lambda t: gr.update(interactive=bool(t.strip())), sms, analyze, queue=False, show_progress="hidden")
    sms.input(lambda: EMPTY, None, result, queue=False, show_progress="hidden")  # editing drops the old verdict
    for chip, text in zip(chips, EXAMPLES.values()):
        chip.click(lambda t=text: (t, EMPTY), None, [sms, result], queue=False, show_progress="hidden")
    clear.click(lambda: ("", EMPTY), None, [sms, result], queue=False, show_progress="hidden")
    analyze.click(lock, None, controls + [result], queue=False, show_progress="hidden") \
        .then(check, sms, result, show_progress="hidden") \
        .then(unlock, sms, controls, show_progress="hidden")

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", css=CSS, theme=THEME, footer_links=[])
