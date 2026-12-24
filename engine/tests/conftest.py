"""Shared test setup: a throwaway AISTORE_HOME, and no network, GPU or subprocesses.

paths.py reads the environment when it is imported, so the variables are set here,
before anything imports aistore_engine.
"""

import atexit
import os
import shutil
import socket
import subprocess
import tempfile
from pathlib import Path

_HOME = tempfile.mkdtemp(prefix="aistore-test-")
atexit.register(shutil.rmtree, _HOME, ignore_errors=True)
os.environ["AISTORE_HOME"] = _HOME
os.environ["AISTORE_CATALOG_DIR"] = str(Path(__file__).resolve().parents[2] / "catalog")

import pytest  # noqa: E402

from aistore_engine import catalog, hardware, paths, state  # noqa: E402

assert paths.HOME == Path(_HOME), "tests must never use the real data folder"


@pytest.fixture(autouse=True)
def isolated(monkeypatch):
    """Every test starts with empty state and caches; external access fails loudly."""

    def blocked(*args, **kwargs):
        raise AssertionError(f"test tried to use the network or start a program: {args[:1]}")

    real_connect = socket.socket.connect
    real_connect_ex = socket.socket.connect_ex

    def check_loopback(address):
        # asyncio on Windows only needs loopback: the event loop's self-pipe is a
        # socket.socketpair() that connects internally (never through these methods).
        # Everything else - other hosts, and the engine's own port - must not leave
        # the machine.
        if (not isinstance(address, tuple) or len(address) < 2
                or address[0] not in ("127.0.0.1", "::1") or address[1] == 47860):
            blocked(address)

    def loopback_only(sock, address):
        check_loopback(address)
        return real_connect(sock, address)

    def loopback_only_ex(sock, address):
        # validate only: connect_ex must not perform a real connect first, or it
        # would report WSAEISCONN instead of its own result code.
        check_loopback(address)
        return real_connect_ex(sock, address)

    monkeypatch.setattr(socket.socket, "connect", loopback_only)
    monkeypatch.setattr(socket.socket, "connect_ex", loopback_only_ex)
    monkeypatch.setattr(socket, "create_connection", blocked)
    monkeypatch.setattr(socket, "getaddrinfo", blocked)
    monkeypatch.setattr(socket, "gethostbyname", blocked)
    monkeypatch.setattr(socket, "gethostbyname_ex", blocked)
    monkeypatch.setattr(subprocess, "run", blocked)
    monkeypatch.setattr(subprocess, "Popen", blocked)

    monkeypatch.setattr(catalog, "_catalog", None)
    hardware._cache.clear()
    for store in (state.installed, state.settings, state.reviews, state.consents):
        store.path.unlink(missing_ok=True)
    shutil.rmtree(paths.MODELS, ignore_errors=True)
    paths.MODELS.mkdir(parents=True)
    yield
    hardware._cache.clear()


def make_hw(vram=0.0, ram=16.0, backend="vulkan", unified=False, disk=500.0):
    return {"vram_gb": vram, "ram_gb": ram, "backend": backend, "unified_memory": unified,
            "disk_free_gb": disk, "tier": hardware.tier_for(vram, unified, ram), "gpu": "Test GPU"}


def make_model(mid, app="image", category=None, quality=50, variants=None, commercial="yes", **extra):
    return {"id": mid, "name": mid.upper(), "app": app, "category": category, "quality": quality,
            "available": True, "license": {"name": "Test", "commercial": commercial},
            "variants": variants or [variant()], **extra}


def variant(vid="v", tier="eco", vram=2, ram=4, disk=1.0):
    return {"id": vid, "tier": tier, "vram_gb": vram, "ram_gb": ram, "disk_gb": disk}


@pytest.fixture
def use_catalog(monkeypatch):
    def use(*models, pipelines=()):
        monkeypatch.setattr(catalog, "_catalog",
                            {"version": "test", "models": list(models), "pipelines": list(pipelines)})
    return use


def set_installed(*model_ids, variant_id="v"):
    state.installed.save({m: {"model_id": m, "variant": variant_id} for m in model_ids})
