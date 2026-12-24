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
    options = [cmd[i + 1] for i, a in enumerate(cmd) if a == "--session-option"]
    assert options == ["ace_step.mem_saver=true", "ace_step.vae_tile_frames=256",
                       "ace_step.vae_tile_overlap_frames=32"]


@pytest.mark.parametrize("seconds,expected", [(0, 5), (60, 60), (300, 120)])  # Stable Audio stops at ~120 s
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


def _fake_run(monkeypatch, tmp_path, lines, code=0, size=50):
    path = tmp_path / "out.wav"
    monkeypatch.setattr(music.backends, "_out_path", lambda *a: path)
    monkeypatch.setattr(music.backends, "file_url", lambda p: "/files/out.wav")
    path.write_bytes(bytes(size))
    proc = AsyncMock()
    proc.stdout.readline.side_effect = [line.encode() + b"\n" for line in lines] + [b""]
    proc.wait.return_value = code
    spawn = AsyncMock(return_value=proc)
    monkeypatch.setattr(asyncio, "create_subprocess_exec", spawn)
    monkeypatch.setattr(music.backends, "_kill", AsyncMock())
    return spawn


def test_ace_allows_four_minutes(installed, monkeypatch, tmp_path):
    spawn = _fake_run(monkeypatch, tmp_path, [])
    asyncio.run(music.generate("ace_step", "pop", "", 300, 1, jobs.Job("music", "t")))
    cmd = spawn.call_args.args
    assert cmd[cmd.index("--duration-seconds") + 1] == "240"


def test_progress_follows_real_phases_not_words(installed, monkeypatch, tmp_path):
    job = jobs.Job("music", "t")
    seen = []
    real_update = job.update
    monkeypatch.setattr(job, "update", lambda *a, **k: (seen.append(a), real_update(*a, **k))[1])
    _fake_run(monkeypatch, tmp_path, ["[TRACE ts=1] ace_step.planner.f16_decode 0",
                                      "[TIMING ts=1] ace_step.session.ensure_planner_ms 0.1"])
    asyncio.run(music.generate("ace_step", "pop", "", 30, 1, job))
    labels = [a[1] for a in seen if len(a) > 1]
    assert "Decoding audio" not in labels, "'f16_decode' during loading is not the decode phase"
    assert "Writing the song plan" in labels


def test_failure_message_is_readable_and_private(installed, monkeypatch, tmp_path):
    _fake_run(monkeypatch, tmp_path, [
        "ggml_vulkan: vk::Device::allocateMemory: ErrorOutOfDeviceMemory",
        "audiocpp_cli failed: ACE-Step VAE backend buffer allocation failed",
        "[TIMING ts=1] ace_step.session.vae_decode_ms 1",
        "text_output=my secret song idea",
        "audio_out=C:\\Users\\me\\my-secret-song-idea.wav"], code=1)
    with pytest.raises(RuntimeError) as e:
        asyncio.run(music.generate("ace_step", "my secret song idea", "", 30, 1, jobs.Job("music", "t")))
    msg = str(e.value)
    assert "VAE backend buffer allocation failed" in msg and "ran out of memory" in msg
    assert "secret" not in msg and "TIMING" not in msg


@pytest.mark.parametrize("prompt,lyrics,seed", [("x" * 2001, "", 1), ("pop", "y" * 8001, 1),
                                                ("pop", "", -2), ("pop", "", 2 ** 32)])
def test_bad_requests_fail_before_starting(installed, monkeypatch, tmp_path, prompt, lyrics, seed):
    spawn = _fake_run(monkeypatch, tmp_path, [])
    with pytest.raises(ValueError):
        asyncio.run(music.generate("ace_step", prompt, lyrics, 30, seed, jobs.Job("music", "t")))
    spawn.assert_not_called()
