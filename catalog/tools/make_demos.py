"""Make store demos (pictures, clips, voice samples, example answers) with the models themselves.

Everything shown on a model's store page is then made by us with the open model, so there are no
copyright questions about borrowed screenshots. Needs the engine running and the models installed.

    uv run --project engine python catalog/tools/make_demos.py flux.2-klein-4b kokoro-82m
    uv run --project engine python catalog/tools/make_demos.py --all-installed

Writes files to catalog/media/<model id>/ and records them in the model's manifest under
media.demos; then run build.py.
"""

from __future__ import annotations

import json
import shutil
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
BASE = "http://127.0.0.1:47860"

IMAGE_PROMPTS = [
    ("A cozy pixel-art bakery at dawn, warm light, steam from fresh bread, game background, detailed", "Game background"),
    ("Product photo of a handmade ceramic coffee mug on a wooden table, soft morning window light, shallow depth of field",
     "Product photo"),
    ("Portrait of an elderly fisherman wearing a knitted cap, weathered face, dramatic side light, photorealistic",
     "Portrait"),
    ("Cute cartoon dragon mascot, flat vector illustration, bold outlines, plain white background", "Mascot / logo"),
]
VIDEO_PROMPTS = [
    ("A red fox trots through fresh snow in a quiet pine forest at sunrise, soft golden light, slow camera pan",
     "Text to video"),
]
SPEECH = [
    ("af_heart", "Welcome to AI Store. Everything you hear was generated offline, right on this computer.", "English (US)"),
    ("bm_george", "Good evening. Tonight's story begins in a small village by the sea.", "English (UK)"),
    ("hf_alpha", "à¤¨à¤®à¤¸à¥à¤¤à¥‡! à¤¯à¤¹ à¤†à¤µà¤¾à¤œà¤¼ à¤ªà¥‚à¤°à¥€ à¤¤à¤°à¤¹ à¤†à¤ªà¤•à¥‡ à¤•à¤‚à¤ªà¥à¤¯à¥‚à¤Ÿà¤° à¤ªà¤°, à¤¬à¤¿à¤¨à¤¾ à¤‡à¤‚à¤Ÿà¤°à¤¨à¥‡à¤Ÿ à¤•à¥‡ à¤¬à¤¨à¥€ à¤¹à¥ˆà¥¤", "Hindi"),
    ("ef_dora", "Hola, esta voz se generÃ³ sin conexiÃ³n en tu propio ordenador.", "Spanish"),
]
CHAT_PROMPTS = [
    "Write a friendly two-sentence message inviting my team to a Friday lunch.",
    "Explain in three short bullet points why the sky is blue.",
]


TOOL_CAPTION = {"remove-bg": "Background removed", "depth": "Depth map", "upscale": "Upscaled 4x"}

def call(method: str, path: str, **kw):
    r = httpx.request(method, BASE + path, timeout=None, **kw)
    if r.status_code >= 400:
        raise RuntimeError(f"{path}: {r.text[:300]}")
    return r.json()


def wait(job: dict) -> dict:
    while job["status"] in ("queued", "running"):
        time.sleep(2)
        job = call("GET", f"/api/jobs/{job['id']}")
        print(f"\r  {job['progress'] * 100:5.1f}% {job.get('message') or ''}"[:100].ljust(100), end="", flush=True)
    print()
    if job["status"] != "done":
        raise RuntimeError(job.get("error") or job["status"])
    return job["result"]


def keep(model_id: str, src: str, name: str) -> str:
    d = ROOT / "media" / model_id
    d.mkdir(parents=True, exist_ok=True)
    dest = d / name
    shutil.copy2(src, dest)
    return f"/catalog-media/{model_id}/{name}"


def keep_small(model_id: str, src: str, name: str, max_px: int = 2048) -> str:
    """Store a big result (e.g. a 4x upscale) as a <= max_px JPEG so the installer stays small."""
    import subprocess
    ff = _ffmpeg()
    if not ff:
        return keep(model_id, src, name)
    d = ROOT / "media" / model_id
    d.mkdir(parents=True, exist_ok=True)
    jpg = name.rsplit(".", 1)[0] + ".jpg"
    subprocess.run([ff, "-y", "-v", "error", "-i", src, "-vf",
                    f"scale='min({max_px},iw)':'min({max_px},ih)':force_original_aspect_ratio=decrease",
                    "-q:v", "3", str(d / jpg)], check=True)
    return f"/catalog-media/{model_id}/{jpg}"


def _ffmpeg() -> str | None:
    import glob, os
    return next(iter(glob.glob(os.path.expandvars(
        r"%LOCALAPPDATA%\AIStore\envs\speech\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg*.exe"))), None)


def keep_mp3(model_id: str, src: str, name: str) -> str:
    """Store a long result (e.g. a 30 s song) as a 160 kbps MP3 so the installer stays small."""
    import subprocess
    ff = _ffmpeg()
    if not ff:
        return keep(model_id, src, name)
    d = ROOT / "media" / model_id
    d.mkdir(parents=True, exist_ok=True)
    mp3 = name.rsplit(".", 1)[0] + ".mp3"
    subprocess.run([ff, "-y", "-v", "error", "-i", src, "-c:a", "libmp3lame", "-b:a", "160k", str(d / mp3)], check=True)
    return f"/catalog-media/{model_id}/{mp3}"


# (description, lyrics or None, seconds, seed, caption). Fixed seeds so the demos can be made again.
MUSIC = {
    "stable_audio": [
        ("uplifting lo-fi hip hop beat with warm piano chords, vinyl crackle", None, 20, 7, "Lo-fi beat"),
        ("epic orchestral trailer music, big drums, soaring strings", None, 20, 11, "Orchestral"),
    ],
    "ace_step": [
        ("upbeat indie pop, female vocals, bright guitars, catchy chorus",
         "[Verse]\nMorning light on the window pane\nCoffee cups and the sound of rain\n"
         "[Chorus]\nWe are singing, we are free\nEvery road leads home to me", 30, 42, "Indie pop song with lyrics"),
        ("chill synthwave, retro 80s drums, dreamy pads, instrumental", None, 30, 5, "Synthwave instrumental"),
    ],
}


def demos_for(m: dict, gpu: str) -> list[dict]:
    mid, app = m["id"], m.get("app")
    made_on = f"Made with AI Store on {gpu}"
    out: list[dict] = []
    if app == "image":
        for i, (prompt, cap) in enumerate(IMAGE_PROMPTS):
            r = wait(call("POST", "/api/image", json={"model_id": mid, "prompt": prompt, "width": 1024, "height": 768}))
            out.append({"type": "image", "src": keep(mid, r["image"], f"demo-{i + 1}.png"), "caption": cap,
                        "prompt": prompt, "made_on": made_on})
    elif app == "voice-clone":
        ref = ROOT / "media" / "kokoro-82m" / "demo-2-bm_george.wav"
        for i, text in enumerate(("Welcome to AI Store, where models run on your own computer.",
                                  "A quiet evening is perfect for sharing a good story."), 1):
            r = wait(call("POST", "/api/voice-clone", json={"model_id": mid, "text": text,
                                                            "ref_audio": str(ref), "consent": True}))
            out.append({"type": "audio-pair", "src": keep(mid, r["audio"], f"demo-{i}.wav"),
                        "ref_src": keep(mid, str(ref), f"demo-{i}-reference.wav"),
                        "caption": "Voice cloning", "prompt": text, "made_on": made_on})
    elif app in ("image-tool", "image-edit"):
        images = [ROOT / "media" / "flux.2-klein-4b" / f"demo-{i}.png" for i in (2, 3)]
        instructions = ("Turn the scene into a watercolor painting.", "Change the lighting to a warm sunset.")
        tool = (m.get("run") or {}).get("tool") or "remove-bg"
        if app == "image-tool" and tool not in ("remove-bg", "depth", "upscale"):
            raise ValueError(f"Unknown image tool: {tool}")
        for i in range(2):
            source = images[i] if app == "image-tool" else images[0]
            payload = {"model_id": mid, "input": str(source)}
            if app == "image-edit":
                payload["instruction"] = instructions[i]
            path = f"/api/image-tools/{tool}" if app == "image-tool" else "/api/image-edit"
            r = wait(call("POST", path, json=payload))
            out.append({"type": "compare", "before": keep(mid, str(source), f"demo-{i + 1}-before.png"),
                        "after": (keep_small if tool == "upscale" and app == "image-tool" else keep)(
                            mid, r["image"], f"demo-{i + 1}.png"),
                        "caption": instructions[i] if app == "image-edit" else TOOL_CAPTION.get(tool, tool),
                        "made_on": made_on})
    elif app == "video":
        for i, (prompt, cap) in enumerate(VIDEO_PROMPTS):
            r = wait(call("POST", "/api/video", json={"model_id": mid, "prompt": prompt, "seconds": 2}))
            out.append({"type": "video", "src": keep(mid, r["video"], f"demo-{i + 1}.webm"), "caption": cap,
                        "prompt": prompt, "made_on": made_on})
    elif app == "speak":
        names = {v["name"] for v in m.get("run", {}).get("voices", [])}
        for i, (voice, text, cap) in enumerate(SPEECH):
            if names and voice not in names:
                continue
            r = wait(call("POST", "/api/speak", json={"model_id": mid, "text": text, "voice": voice}))
            out.append({"type": "audio", "src": keep(mid, r["audio"], f"demo-{i + 1}-{voice}.wav"),
                        "caption": f"{cap} · {voice}", "prompt": text, "made_on": made_on})
    elif app == "transcribe":
        tts = next((x for x in call("GET", "/api/catalog")["models"] if x["app"] == "speak" and x.get("installed")), None)
        if tts:
            text = "Meeting notes. We agreed to ship the new menu on Friday, and Priya will send the final designs."
            a = wait(call("POST", "/api/speak", json={"model_id": tts["id"], "text": text, "voice": "am_michael"}))
            r = wait(call("POST", "/api/transcribe", json={"model_id": mid, "input": a["audio"]}))
            out.append({"type": "audio", "src": keep(mid, a["audio"], "demo-input.wav"), "caption": "Input recording",
                        "made_on": made_on})
            out.append({"type": "text", "caption": "Transcript", "prompt": "Transcribe the recording above",
                        "output": r["text"].strip(), "made_on": made_on})
    elif app == "music":
        family = (m.get("run") or {}).get("family")
        for i, (prompt, lyrics, seconds, seed, cap) in enumerate(MUSIC.get(family, []), 1):
            r = wait(call("POST", "/api/music", json={"model_id": mid, "prompt": prompt, "lyrics": lyrics or "",
                                                      "seconds": seconds, "seed": seed}))
            demo = {"type": "audio", "src": keep_mp3(mid, r["audio"], f"demo-{i}.wav"), "caption": cap,
                    "prompt": prompt, "made_on": made_on}
            if lyrics:
                demo["prompt"] = f"{prompt}\n\nLyrics:\n{lyrics}"
            out.append(demo)
    elif app == "chat":
        for prompt in CHAT_PROMPTS:
            r = call("POST", "/api/chat", json={"model_id": mid, "messages": [{"role": "user", "content": prompt}],
                                                 "max_tokens": 400})
            out.append({"type": "text", "caption": "Example answer", "prompt": prompt, "output": r["text"].strip(),
                        "made_on": made_on})
    return out


def main(argv: list[str]) -> None:
    cat = call("GET", "/api/catalog")
    gpu = cat["hardware"].get("gpu") or "CPU"
    by_id = {m["id"]: m for m in cat["models"]}
    ids = [m["id"] for m in cat["models"] if m.get("installed")] if "--all-installed" in argv else \
        [a for a in argv if not a.startswith("--")]
    for mid in ids:
        m = by_id.get(mid)
        if not m or not m.get("installed"):
            print(f"skip {mid}: not installed")
            continue
        print(f"== {mid}")
        try:
            demos = demos_for(m, gpu)
        except Exception as e:  # noqa: BLE001
            print(f"  failed: {e}")
            continue
        if not demos:
            print("  no demo recipe for this model type")
            continue
        f = ROOT / "models" / f"{mid}.json"
        man = json.loads(f.read_text(encoding="utf-8"))
        man.setdefault("media", {})["demos"] = demos
        f.write_text(json.dumps(man, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"  saved {len(demos)} demos")


if __name__ == "__main__":
    main(sys.argv[1:])

