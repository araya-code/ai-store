import asyncio
from unittest.mock import AsyncMock

import pytest

from aistore_engine import jobs, music


@pytest.fixture
def installed(monkeypatch):
    models = {}
    for family, quality in [("stable_audio", 5), ("ace_step", 6)]:
        models[family] = {"name": family, "quality": quality, "app": "music", "runtime": "audiocpp",
                          "run": {"family": family}, "variants": [{"id": "q8", "files": [
                              {"role": "model", "arg": "--model"}]}]}
    rec = {"variant": "q8", "backend": "cpu", "files": {"model": "my model.gguf"}}
    monkeypatch.setattr(music.hardware, "detect", lambda: {"vram_gb": 8})
    monkeypatch.setattr(music.hardware, "verdict", lambda *a: {"level": "ok"})
    monkeypatch.setattr(music.state.installed, "load", lambda: dict.fromkeys(models, rec))
    monkeypatch.setattr(music.catalog, "get", models.get)
    monkeypatch.setattr(music.backends, "_require", lambda mid: (models[mid], rec))
    monkeypatch.setattr(music.backends, "stop_all", lambda: None)
    return models, rec


def test_model_choice(installed):
    assert [m["id"] for m in music.models()] == ["ace_step", "stable_audio"]


def test_ace_args(installed, tmp_path):
    models, rec = installed
    cmd = music._command(models["ace_step"], rec, "pop", "two\nlines", 30, 42, tmp_path / "song.wav")
    assert cmd[cmd.index("--model") + 1] == "my model.gguf"
    assert cmd[cmd.index("--lyrics") + 1] == "two\nlines"
    assert cmd[cmd.index("--task-route") + 1] == "text2music"
    assert cmd[cmd.index("--session-option") + 1] == "ace_step.mem_saver=true"


@pytest.mark.parametrize("seconds,expected", [(0, 5), (60, 60), (300, 240)])
def test_instrumental(installed, monkeypatch, tmp_path, seconds, expected):
    path = tmp_path / "test.wav"
    monkeypatch.setattr(music.backends, "_out_path", lambda *a: path)
    monkeypatch.setattr(music.backends, "file_url", lambda p: "/files/test.wav")
    proc = AsyncMock()
    proc.stdout.readline.side_effect = [b"step 1/8\n", b""]
    proc.wait.return_value = 0
    spawn = AsyncMock(return_value=proc)
    monkeypatch.setattr(asyncio, "create_subprocess_exec", spawn)
    path.write_bytes(bytes(50))
    result = asyncio.run(music.generate("stable_audio", "jazz", "ignored", seconds, 1, jobs.Job("music", "test")))
    cmd = spawn.call_args.args
    assert cmd[cmd.index("--duration-seconds") + 1] == str(expected)
    assert "--lyrics" not in cmd and "--task-route" not in cmd
    assert result["note"] and not result["lyrics"] and result["seconds"] == expected


def test_cancel_removes_partial_file(installed, monkeypatch, tmp_path):
    path = tmp_path / "partial.wav"
    monkeypatch.setattr(music.backends, "_out_path", lambda *a: path)
    job = jobs.Job("music", "test")
    proc = AsyncMock()

    async def cancel():
        path.touch()
        job.cancel_requested = True
        return b"loading"

    proc.stdout.readline.side_effect = cancel
    monkeypatch.setattr(asyncio, "create_subprocess_exec", AsyncMock(return_value=proc))
    kill = AsyncMock()
    monkeypatch.setattr(music.backends, "_kill", kill)
    with pytest.raises(jobs.Cancelled):
        asyncio.run(music.generate("ace_step", "pop", "", 30, 1, job))
    kill.assert_awaited_once_with(proc)
    assert not path.exists()
