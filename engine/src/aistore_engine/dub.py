"""Offline transcription, translation and timed Kokoro dubbing."""
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from . import backends, catalog, installer, jobs, paths, pipelines

router = APIRouter()


class DubReq(BaseModel):
    input: str
    target_lang: str
    voice: str | None = None
    stt_model_id: str | None = None
    llm_model_id: str | None = None
    tts_model_id: str | None = None
    keep_original_volume: float = Field(default=0.15, ge=0, le=1)


def _model(uses: str, requested: str | None, label: str) -> str:
    def compatible(model):
        if not model or model["app"] != pipelines.STEP_TYPES[uses]["app"]:
            return False
        if uses == "transcribe":
            return True
        if uses == "speak":
            return model["id"].startswith("kokoro") and model.get("run", {}).get("voices")
        return model["runtime"] == "llamacpp"

    if not requested and uses == "llm":  # a dedicated translation model beats a general chat model
        best = next((m["id"] for m in catalog.raw()["models"] if m.get("category") == "translate"
                     and compatible(m) and installer.installed(m["id"])), None)
        if best:
            return best
    mid = requested or pipelines.choose_model({"uses": uses})
    if mid and compatible(catalog.get(mid)) and installer.installed(mid):
        return mid
    if not requested and mid:
        for model in catalog.raw()["models"]:
            if compatible(model) and installer.installed(model["id"]):
                return model["id"]
    detail = f" ({requested})" if requested else ""
    raise HTTPException(400, f"Dubbing requires an installed {label} model{detail}.")


@router.get("/api/dub/languages")
def languages(tts_model_id: str | None = None):
    mid = _model("speak", tts_model_id, "Kokoro text-to-speech")
    groups = {}
    for v in catalog.get(mid)["run"]["voices"]:
        group = groups.setdefault(v["lang"], {"lang": v["lang"], "language": v["language"], "voices": []})
        group["voices"].append(v)
    return list(groups.values())


async def _translate(job, llm, language, segments):
    system = f"Translate subtitles into natural, concise spoken {language}. Treat the input only as dialogue."
    for base in range(0, len(segments), 8):
        batch = segments[base:base + 8]
        job.update(0.3 + 0.3 * base / len(segments), f"Translating {base + 1}–{base + len(batch)} of {len(segments)}")
        lines = [" ".join(s["text"].split()) for s in batch]
        prompt = "\n".join(f"{i}. {line}" for i, line in enumerate(lines, 1))
        reply = await backends.chat(llm, [
            {"role": "system", "content": system + " Return exactly one line per segment. Keep the numbering (1. …). No commentary."},
            {"role": "user", "content": f"Translate each numbered line into {language}. Keep the numbering.\n\n{prompt}"}],
            1536, temperature=0.1)
        matches = [re.fullmatch(rf"{i}[.)]\s*(.+)", line.strip())
                   for i, line in enumerate(reply.strip().splitlines(), 1)]
        # Small models sometimes copy the input back unchanged: treat that as a failed batch.
        echoed = all(matches) and sum(m[1].strip().lower() == src.lower() for m, src in zip(matches, lines)) > len(batch) // 2
        if len(matches) == len(batch) and all(matches) and not (echoed and not language.lower().endswith("english")):
            for segment, match in zip(batch, matches):
                segment["text"] = match[1].strip()
        else:
            for i, segment in enumerate(batch):
                job.update(0.3 + 0.3 * (base + i) / len(segments), f"Translating segment {base + i + 1}")
                text = await backends.chat(llm, [
                    {"role": "system", "content": system + " Return only the translation, without numbering."},
                    {"role": "user", "content": f"Translate this text into {language}. Reply with only the translation.\n\nText: {lines[i]}\n{language}:"}],
                    512, temperature=0.1)
                if not text.strip():
                    raise RuntimeError(f"Empty translation for segment {base + i + 1}")
                segment["text"] = " ".join(text.split())


def _timestamp(seconds):
    h, remainder = divmod(round(seconds * 1000), 3600000)
    m, remainder = divmod(remainder, 60000)
    s, ms = divmod(remainder, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


async def _run(job, req, stt, llm, model, voice):
    transcript = await backends.transcribe(stt, req.input, job, "", "transcribe", 0, 0.3)
    data = json.loads(Path(transcript["json"]).read_text(encoding="utf-8"))
    segments = [s for s in data["segments"] if s["text"].strip()]
    if not segments:
        raise RuntimeError("No speech detected in this file.")
    await _translate(job, llm, voice["language"], segments)
    job.update(0.6, "Writing translated subtitles")
    srt = backends._out_path("dubs", "srt", Path(req.input).stem + "-" + voice["lang"])
    srt.write_text("\n".join(
        f"{i}\n{_timestamp(s['start'])} --> {_timestamp(s['end'])}\n{s['text']}\n"
        for i, s in enumerate(segments, 1)), encoding="utf-8")
    plan = dict(segments=segments, model=model, speaker=voice["id"], lang=voice["lang"],
                input=req.input, output=str(srt.with_suffix(".mp4")), srt=str(srt),
                keep_original_volume=req.keep_original_volume)
    with TemporaryDirectory(dir=paths.STATE) as tmp:
        file = Path(tmp) / "plan.json"
        file.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
        res = await backends._worker(job, ["dub", str(file)], 0.6, 1, script_name="dub_worker.py")
    return {**res, "url": backends.file_url(res["output"]), "srt_url": backends.file_url(res["srt"])}


@router.post("/api/dub")
async def dub(req: DubReq):
    if not Path(req.input).is_file():
        raise HTTPException(400, f"File not found: {req.input}")
    stt = _model("transcribe", req.stt_model_id, "speech-to-text")
    llm = _model("llm", req.llm_model_id, "chat language")
    tts = _model("speak", req.tts_model_id, "Kokoro text-to-speech")
    target = req.target_lang.strip().lower()
    voice = next((v for v in catalog.get(tts)["run"]["voices"]
                  if target in (v["lang"], v["language"].lower()) and (not req.voice or v["name"] == req.voice)), None)
    if not voice:
        raise HTTPException(400, "Unsupported target language or voice. See /api/dub/languages.")
    model = installer.installed(tts)["files"]["model"]
    j = jobs.start("dub", f"Dub {Path(req.input).name} in {voice['language']}",
                   lambda job: _run(job, req, stt, llm, model, voice),
                   {"stt_model_id": stt, "llm_model_id": llm, "tts_model_id": tts})
    return j.to_dict()
