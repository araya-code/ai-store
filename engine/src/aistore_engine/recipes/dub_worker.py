"""CPU-only Kokoro dubbing worker. Invoked with dub PLAN.json."""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import sherpa_onnx
import soundfile as sf

LANG_FIX = {"en-gb": "en", "fr-fr": "fr"}


def progress(p: float, msg: str) -> None:
    print(f"PROGRESS {p:.3f} {msg}", flush=True)


def result(obj: dict) -> None:
    print("RESULT " + json.dumps(obj, ensure_ascii=False), flush=True)


def voice_model(d: Path, lang: str):
    lex = ",".join(str(p) for p in sorted(d.glob("lexicon-*.txt")))
    cfg = sherpa_onnx.OfflineTtsConfig(
        model=sherpa_onnx.OfflineTtsModelConfig(
            kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
                model=str(d / "model.onnx"), voices=str(d / "voices.bin"), tokens=str(d / "tokens.txt"),
                data_dir=str(d / "espeak-ng-data"), lexicon=lex, lang=LANG_FIX.get(lang, lang)),
            num_threads=min(8, os.cpu_count() or 4), provider="cpu"),
        max_num_sentences=1)
    return sherpa_onnx.OfflineTts(cfg)


def dub(plan: dict) -> dict:
    started = time.monotonic()
    progress(0.02, "Loading Kokoro")
    engine = voice_model(Path(plan["model"]), plan["lang"])
    rate = engine.sample_rate
    progress(0.08, "Decoding original audio")
    ffmpeg = [imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-hide_banner", "-nostats"]
    source = ["-i", plan["input"]]
    decoded = subprocess.run([*ffmpeg, *source, "-map", "0:a:0", "-af", "aresample=async=1:first_pts=0",
                              "-ac", "1", "-ar", str(rate),
                              "-f", "f32le", "-"], capture_output=True)
    info = decoded.stderr.decode(errors="replace")
    if decoded.returncode or not decoded.stdout:
        if "does not contain any stream" in info or "matches no streams" in info:
            raise RuntimeError("This file has no audio track.")
        raise RuntimeError("Cannot decode audio track: " + info[-600:])
    # Reuse ffmpeg's input probe and select the first non-cover video, like 0:V:0 below.
    video = next((line.split("Video:", 1)[1].strip().split()[0].rstrip(",")
                  for line in info.splitlines() if line.strip().startswith("Stream #0:")
                  and "Video:" in line and "attached pic" not in line), None)
    original = np.frombuffer(decoded.stdout, dtype="<f4")
    length = len(original)
    duration = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info)
    if video and duration:
        h, m, s = map(float, duration.groups())
        length = round((3600 * h + 60 * m + s) * rate) or length
    mix = np.zeros(length, dtype=np.float32)
    count = min(length, len(original))
    np.multiply(original[:count], plan["keep_original_volume"], out=mix[:count])
    del original, decoded

    segments = plan["segments"]
    cursor = drifted = 0
    for i, segment in enumerate(segments):
        progress(0.12 + 0.8 * i / len(segments), f"Speaking segment {i + 1} of {len(segments)}")
        scheduled = round(segment["start"] * rate)
        start = max(cursor, scheduled)
        if start - scheduled > rate:
            drifted += 1
        if start >= length:
            continue
        slot = max(1, round(segment["end"] * rate) - scheduled)
        audio = engine.generate(segment["text"], sid=plan["speaker"], speed=1.0)
        speed = min(1.5, len(audio.samples) / slot)
        if speed > 1:
            audio = engine.generate(segment["text"], sid=plan["speaker"], speed=speed)
        clip = np.array(audio.samples, dtype=np.float32)
        if len(clip) > length - start:
            clip = clip[:length - start]
            fade = min(len(clip), rate // 50)
            clip[-fade:] *= np.linspace(1, 0, fade)
        cursor = start + len(clip)
        mix[start:cursor] += clip

    progress(0.94, "Saving dubbed media")
    np.clip(mix, -1, 1, out=mix)
    output = Path(plan["output"]).with_suffix(".mp4" if video else ".wav")
    if video:
        inputs = [*ffmpeg, "-loglevel", "error", *source, "-f", "f32le", "-ac", "1",
                  "-ar", str(rate), "-i", "-", "-map", "0:V:0", "-map", "1:a:0"]
        mux = ["-c:a", "aac", "-movflags", "+faststart", str(output)]
        pcm = memoryview(mix).cast("B")
        if output.exists():
            raise FileExistsError(output)
        if video not in {"h264", "hevc", "av1", "mpeg4"} or subprocess.run(
                [*inputs, "-c:v", "copy", *mux], input=pcm).returncode:
            # Replace any partial output left by a failed stream copy.
            subprocess.run([*inputs, "-y", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                            "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-preset", "veryfast",
                            "-crf", "20", *mux], input=pcm, check=True)
    else:
        sf.write(output, mix, rate, subtype="PCM_16")
    return {"output": str(output), "srt": plan["srt"], "drifted": drifted,
            "seconds": round(time.monotonic() - started, 2)}


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "dub":
        raise SystemExit("Usage: dub_worker.py dub PLAN.json")
    result(dub(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))))
