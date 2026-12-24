"""runtimes._download: a dropped connection resumes with an HTTP Range request."""

import asyncio

import httpx
import pytest

from aistore_engine import runtimes

DATA = b"0123456789" * 100  # 1000 bytes


class FakeJob:
    def update(self, *a, **k):
        pass


def run(coro):
    return asyncio.run(coro)


@pytest.fixture
def client_with(monkeypatch):
    def install(handler):
        real = httpx.AsyncClient
        monkeypatch.setattr(runtimes.httpx, "AsyncClient",
                            lambda **kw: real(transport=httpx.MockTransport(handler), **kw))

        async def no_sleep(_):
            return None
        monkeypatch.setattr(runtimes.asyncio, "sleep", no_sleep)
    return install


def test_resumes_after_a_dropped_connection(tmp_path, client_with):
    calls = []

    def handler(req):
        rng = req.headers.get("range")
        calls.append(rng)
        if rng is None:  # first try: server says 1000 bytes but the connection dies after 400
            return httpx.Response(200, headers={"content-length": "1000"}, content=DATA[:400])
        start = int(rng.split("=")[1].rstrip("-"))
        return httpx.Response(206, content=DATA[start:])

    client_with(handler)
    dest = tmp_path / "rt.zip"
    run(runtimes._download("https://example.test/rt.zip", dest, FakeJob(), "rt", 0, 1))
    assert dest.read_bytes() == DATA
    assert calls == [None, "bytes=400-"]


def test_restarts_when_server_ignores_range(tmp_path, client_with):
    n = {"i": 0}

    def handler(req):
        n["i"] += 1
        if n["i"] == 1:
            return httpx.Response(200, headers={"content-length": "1000"}, content=DATA[:300])
        return httpx.Response(200, content=DATA)  # no 206: whole file again

    client_with(handler)
    dest = tmp_path / "rt.zip"
    run(runtimes._download("https://example.test/rt.zip", dest, FakeJob(), "rt", 0, 1))
    assert dest.read_bytes() == DATA


def test_gives_up_with_a_clear_message(tmp_path, client_with):
    def handler(req):
        raise httpx.ReadError("boom")

    client_with(handler)
    with pytest.raises(RuntimeError, match="kept failing"):
        run(runtimes._download("https://example.test/rt.zip", tmp_path / "x.zip", FakeJob(), "rt", 0, 1, attempts=3))


def test_404_is_not_retried(tmp_path, client_with):
    calls = []

    def handler(req):
        calls.append(1)
        return httpx.Response(404)

    client_with(handler)
    with pytest.raises(httpx.HTTPStatusError):
        run(runtimes._download("https://example.test/rt.zip", tmp_path / "x.zip", FakeJob(), "rt", 0, 1))
    assert len(calls) == 1
