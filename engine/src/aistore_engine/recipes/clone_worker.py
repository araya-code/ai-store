"""Voice cloning worker. Runs inside the isolated 'speech' uv environment, not the engine's.

  python clone_worker.py clone --model DIR --ref-audio FILE --text-file FILE --out OUT.wav [--ref-text "..."] [--speed 1.0]

Model: Pocket TTS (Kyutai) through sherpa-onnx. It learns the voice from the audio alone, so
--ref-text is accepted for callers that have a transcript but is not used.

Progress lines: "PROGRESS <0..1> <message>". Last line: "RESULT <json>".
Libraries used: sherpa-onnx (Apache-2.0), soundfile, imageio-ffmpeg.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

SAMPLE_RATE = 24000      # what Pocket TTS's voice encoder expects
MIN_REF_SECONDS = 3.0
MAX_REF_SECONDS = 15.0


def progress(p: float, msg: str) -> None:
    print(f"PROGRESS {p:.3f} {msg}", flush=True)


def result(obj: dict) -> None:
    print("RESULT " + json.dumps(obj, ensure_ascii=False), flush=True)


def ffmpeg(args: list[str], stdin: bytes | None = None) -> bytes:
    import imageio_ffmpeg

    r = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error", *args],
                       input=stdin if stdin is not None else b"", capture_output=True)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg: " + r.stderr.decode("utf-8", errors="replace").strip()[-400:])
    return r.stdout


def load_reference(path: str):
    """Decode any audio/video file to 24 kHz mono float32 and check it is usable as a voice sample."""
    import numpy as np

    try:
        # Only the first 60 s are decoded: a long recording must not fill RAM (the model uses ~15 s).
        raw = ffmpeg(["-t", "60", "-i", path, "-vn", "-f", "f32le", "-ac", "1", "-ar", str(SAMPLE_RATE), "-"])
    except RuntimeError as e:
        raise RuntimeError(f"Could not read the reference clip. Use an audio or video file with sound. ({e})") from e
    samples = np.frombuffer(raw, dtype=np.float32)
    # Drop silence at both ends: the model only looks at the first seconds of the clip.
    loud = np.flatnonzero(np.abs(samples) > 0.01)
    if not len(loud):
        raise RuntimeError("The reference clip is silent. Record it again, closer to the microphone.")
    samples = samples[loud[0]:loud[-1] + 1]
    seconds = len(samples) / SAMPLE_RATE
    if seconds < MIN_REF_SECONDS:
        raise RuntimeError(f"The reference clip has only {seconds:.1f}s of sound. Use 5 to 15 seconds of clear speech.")
    return samples[:int(MAX_REF_SECONDS * SAMPLE_RATE)].copy()


def change_speed(samples, sample_rate: int, speed: float):
    """Change tempo without changing pitch (Pocket TTS has no speed control of its own)."""
    import numpy as np

    fmt = ["-f", "f32le", "-ac", "1", "-ar", str(sample_rate)]
    raw = ffmpeg([*fmt, "-i", "-", "-af", f"atempo={speed}", *fmt, "-"], samples.tobytes())
    return np.frombuffer(raw, dtype=np.float32)


def clone(a) -> dict:
    import numpy as np
    import sherpa_onnx
    import soundfile as sf

    text = Path(a.text_file).read_text(encoding="utf-8").strip()
    if not text:
        raise RuntimeError("There is no text to speak.")
    speed = min(2.0, max(0.5, float(a.speed)))
    progress(0.02, "Reading the reference clip")
    ref = load_reference(a.ref_audio)

    progress(0.08, "Loading voice cloning model")
    d = Path(a.model)
    cfg = sherpa_onnx.OfflineTtsConfig(
        model=sherpa_onnx.OfflineTtsModelConfig(
            pocket=sherpa_onnx.OfflineTtsPocketModelConfig(
                lm_flow=str(d / "lm_flow.int8.onnx"), lm_main=str(d / "lm_main.int8.onnx"),
                encoder=str(d / "encoder.onnx"), decoder=str(d / "decoder.int8.onnx"),
                text_conditioner=str(d / "text_conditioner.onnx"), vocab_json=str(d / "vocab.json"),
                token_scores_json=str(d / "token_scores.json")),
            num_threads=min(4, os.cpu_count() or 4), provider="cpu"))
    if not cfg.validate():
        raise RuntimeError("Voice cloning model files are missing. Uninstall the model and install it again.")
    engine = sherpa_onnx.OfflineTts(cfg)

    gen = sherpa_onnx.GenerationConfig()
    gen.reference_audio = ref
    gen.reference_sample_rate = SAMPLE_RATE
    gen.num_steps = 5
    gen.extra["max_reference_audio_len"] = str(MAX_REF_SECONDS)

    progress(0.2, "Speaking in the cloned voice")
    t0 = time.time()

    def on_chunk(_samples, p: float) -> int:
        progress(0.2 + 0.75 * min(1.0, p), "Speaking in the cloned voice")
        return 1  # sherpa-onnx: 1 = keep going, 0 = stop

    audio = engine.generate(text, gen, on_chunk)
    samples = np.asarray(audio.samples, dtype=np.float32)
    if not len(samples):
        raise RuntimeError("The model produced no audio. Try different text or another reference clip.")
    if abs(speed - 1.0) > 0.01:
        samples = change_speed(samples, audio.sample_rate, speed)
    with sf.SoundFile(a.out, "w", samplerate=audio.sample_rate, channels=1, subtype="PCM_16") as f:
        f.comment = "AI-generated voice clone made with AI Store (Pocket TTS by Kyutai)"
        f.write(samples)
    return {"audio": a.out, "duration": round(len(samples) / audio.sample_rate, 2),
            "seconds": round(time.time() - t0, 2), "sample_rate": audio.sample_rate}


def main() -> None:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("clone")
    c.add_argument("--model", required=True)
    c.add_argument("--ref-audio", required=True)
    c.add_argument("--ref-text", default="")
    c.add_argument("--text-file", required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--speed", default="1.0")
    result(clone(p.parse_args()))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        print(f"ERROR {type(e).__name__}: {e}", file=sys.stderr, flush=True)
        raise
