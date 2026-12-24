"""Background jobs (installs, generations, pipelines) with progress the UI can poll."""

from __future__ import annotations

import asyncio
import threading
import time
import traceback
import uuid
from typing import Any, Awaitable, Callable

_jobs: dict[str, "Job"] = {}
_lock = threading.Lock()


class Cancelled(Exception):
    pass


class Job:
    def __init__(self, kind: str, title: str, meta: dict[str, Any] | None = None):
        self.id = uuid.uuid4().hex[:12]
        self.kind = kind
        self.title = title
        self.meta = meta or {}
        self.status = "queued"          # queued | running | done | error | cancelled
        self.progress = 0.0             # 0..1
        self.message = ""
        self.logs: list[str] = []
        self.result: Any = None
        self.error: str | None = None
        self.created = time.time()
        self.finished: float | None = None
        self.cancel_requested = False

    def update(self, progress: float | None = None, message: str | None = None) -> None:
        if self.cancel_requested:
            raise Cancelled()
        if progress is not None:
            self.progress = max(0.0, min(1.0, progress))
        if message is not None:
            self.message = message

    def log(self, line: str) -> None:
        self.logs.append(line.rstrip())
        if len(self.logs) > 400:
            self.logs = self.logs[-400:]

    def to_dict(self, logs: bool = False) -> dict[str, Any]:
        d = {
            "id": self.id, "kind": self.kind, "title": self.title, "meta": self.meta,
            "status": self.status, "progress": round(self.progress, 4), "message": self.message,
            "result": self.result, "error": self.error, "created": self.created, "finished": self.finished,
        }
        if logs:
            d["logs"] = self.logs[-200:]
        return d


def start(kind: str, title: str, fn: Callable[[Job], Awaitable[Any]], meta: dict[str, Any] | None = None) -> Job:
    job = Job(kind, title, meta)
    with _lock:
        _jobs[job.id] = job

    async def runner() -> None:
        job.status = "running"
        try:
            job.result = await fn(job)
            job.status = "done"
            job.progress = 1.0
        except Cancelled:
            job.status = "cancelled"
        except Exception as e:  # noqa: BLE001
            job.status = "error"
            job.error = f"{type(e).__name__}: {e}"
            job.log(traceback.format_exc())
        finally:
            job.finished = time.time()

    asyncio.get_running_loop().create_task(runner())
    return job


def get(job_id: str) -> Job | None:
    return _jobs.get(job_id)


def all_jobs() -> list[Job]:
    return sorted(_jobs.values(), key=lambda j: j.created, reverse=True)[:100]


def cancel(job_id: str) -> bool:
    j = _jobs.get(job_id)
    if j and j.status in ("queued", "running"):
        j.cancel_requested = True
        return True
    return False


async def wait(job: Job, timeout: float | None = None) -> Job:
    start_t = time.time()
    while job.status in ("queued", "running"):
        if timeout and time.time() - start_t > timeout:
            break
        await asyncio.sleep(0.3)
    return job
