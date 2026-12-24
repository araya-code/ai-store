"""Speech worker. Runs inside the isolated 'speech' uv environment, not the engine's.

  python speech_worker.py transcribe --engine whisper|parakeet --model DIR --input FILE --out OUT.json [--language xx] [--task transcribe|translate]
  python speech_worker.py tts --model DIR --text-file FILE --out OUT.wav [--speaker 3] [--speed 1.0] [--lang en-us]

Progress lines: "PROGRESS <0..1> <message>". Last line: "RESULT <json>".
Libraries used: faster-whisper (MIT), sherpa-onnx (Apache-2.0), imageio-ffmpeg.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path


def progress(p: float, msg: str) -> None:
    print(f"PROGRESS {p:.3f} {msg}", flush=True)


def result(obj: dict) -> None:
    print("RESULT " + json.dumps(obj, ensure_ascii=False), flush=True)


def load_audio_16k(path: str):
    """Decode any audio/video file to 16 kHz mono float32 with the bundled ffmpeg."""
    import imageio_ffmpeg
    import numpy as np

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    out = subprocess.run([ffmpeg, "-nostdin", "-i", path, "-map", "0:a:0",
                          "-af", "aresample=async=1:first_pts=0", "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True)
    if out.returncode:
        if b"does not contain any stream" in out.stderr or b"matches no streams" in out.stderr:
            raise RuntimeError("This file has no audio track.")
        out.check_returncode()
    return np.frombuffer(out.stdout, dtype=np.float32), 16000


def srt_time(t: float) -> str:
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s % 1) * 1000):03d}"


def write_outputs(segments: list[dict], out_json: Path, extra: dict) -> dict:
    text = " ".join(s["text"].strip() for s in segments).strip()
    srt = "\n".join(f"{i}\n{srt_time(s['start'])} --> {srt_time(s['end'])}\n{s['text'].strip()}\n"
                    for i, s in enumerate(segments, 1))
    out_json.write_text(json.dumps({"text": text, "segments": segments, **extra}, ensure_ascii=False, indent=1),
                        encoding="utf-8")
    out_json.with_suffix(".srt").write_text(srt, encoding="utf-8")
    out_json.with_suffix(".txt").write_text(text, encoding="utf-8")
    return {"text": text, "json": str(out_json), "srt": str(out_json.with_suffix(".srt")),
            "txt": str(out_json.with_suffix(".txt")), "segments": len(segments), **extra}


def transcribe_whisper(a) -> dict:
    from faster_whisper import WhisperModel

    progress(0.02, "Loading Whisper model")
    model = WhisperModel(a.model, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
    # Decode with the bundled ffmpeg ourselves: works for any audio/video and avoids PyAV version clashes.
    samples, _ = load_audio_16k(a.input)
    segs, info = model.transcribe(samples, language=a.language or None, task=a.task, vad_filter=True,
                                  beam_size=5)
    duration = max(1.0, info.duration)
    out = []
    for s in segs:
        out.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text})
        progress(min(0.99, s.end / duration), f"Transcribed {s.end:.0f}s of {duration:.0f}s")
    return write_outputs(out, Path(a.out), {"language": info.language, "duration": round(duration, 1)})


def transcribe_parakeet(a) -> dict:
    import sherpa_onnx

    d = Path(a.model)
    progress(0.02, "Loading Parakeet model")
    rec = sherpa_onnx.OfflineRecognizer.from_transducer(
        encoder=str(d / "encoder.int8.onnx"), decoder=str(d / "decoder.int8.onnx"),
        joiner=str(d / "joiner.int8.onnx"), tokens=str(d / "tokens.txt"),
        num_threads=min(8, os.cpu_count() or 4), model_type="nemo_transducer")
    samples, sr = load_audio_16k(a.input)
    chunk = 20 * sr
    out = []
    total = max(1, len(samples))
    for start in range(0, len(samples), chunk):
        piece = samples[start:start + chunk]
        st = rec.create_stream()
        st.accept_waveform(sr, piece)
        rec.decode_stream(st)
        t0 = start / sr
        txt = st.result.text
        if txt.strip():
            out.append({"start": round(t0, 2), "end": round(t0 + len(piece) / sr, 2), "text": txt})
        progress(min(0.99, (start + len(piece)) / total), f"Transcribed {(start + len(piece)) / sr:.0f}s")
    return write_outputs(out, Path(a.out), {"language": "auto", "duration": round(len(samples) / sr, 1)})


# Kokoro voice language tags -> the codes sherpa-onnx's espeak-ng front end accepts.
LANG_FIX = {"en-gb": "en", "fr-fr": "fr"}


def tts(a) -> dict:
    import sherpa_onnx
    import soundfile as sf

    d = Path(a.model)
    progress(0.05, "Loading voice model")
    lex = ",".join(str(p) for p in sorted(d.glob("lexicon-*.txt")))
    cfg = sherpa_onnx.OfflineTtsConfig(
        model=sherpa_onnx.OfflineTtsModelConfig(
            kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
                model=str(d / "model.onnx"), voices=str(d / "voices.bin"), tokens=str(d / "tokens.txt"),
                data_dir=str(d / "espeak-ng-data"), lexicon=lex, lang=LANG_FIX.get(a.lang, a.lang or "")),
            num_threads=min(8, os.cpu_count() or 4), provider="cpu"),
        max_num_sentences=1)
    engine = sherpa_onnx.OfflineTts(cfg)
    text = Path(a.text_file).read_text(encoding="utf-8")
    progress(0.2, "Speaking")
    t0 = time.time()
    audio = engine.generate(text, sid=int(a.speaker), speed=float(a.speed))
    sf.write(a.out, audio.samples, samplerate=audio.sample_rate, subtype="PCM_16")
    dur = len(audio.samples) / audio.sample_rate
    return {"audio": a.out, "duration": round(dur, 2), "seconds": round(time.time() - t0, 2),
            "sample_rate": audio.sample_rate}


def main() -> None:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("transcribe")
    t.add_argument("--engine", default="whisper")
    t.add_argument("--model", required=True)
    t.add_argument("--input", required=True)
    t.add_argument("--out", required=True)
    t.add_argument("--language", default="")
    t.add_argument("--task", default="transcribe")
    s = sub.add_parser("tts")
    s.add_argument("--model", required=True)
    s.add_argument("--text-file", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--speaker", default="3")
    s.add_argument("--speed", default="1.0")
    s.add_argument("--lang", default="")
    a = p.parse_args()
    if a.cmd == "transcribe":
        res = transcribe_parakeet(a) if a.engine == "parakeet" else transcribe_whisper(a)
    else:
        res = tts(a)
    result(res)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        print(f"ERROR {type(e).__name__}: {e}", file=sys.stderr, flush=True)
        raise
