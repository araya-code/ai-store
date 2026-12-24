"""Command line: aistore-engine serve | mcp | hardware | catalog | install <id>."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys

from . import paths


def main() -> None:
    p = argparse.ArgumentParser(prog="aistore-engine")
    sub = p.add_subparsers(dest="cmd")
    s = sub.add_parser("serve", help="run the local engine (UI + API)")
    s.add_argument("--port", type=int, default=paths.DEFAULT_PORT)
    m = sub.add_parser("mcp", help="run the MCP server (stdio by default)")
    m.add_argument("--http", type=int, default=None, help="serve streamable HTTP on this port instead")
    sub.add_parser("hardware", help="print detected hardware and tier")
    sub.add_parser("catalog", help="print catalog with fit verdicts for this PC")
    i = sub.add_parser("install", help="install a model from the catalog")
    i.add_argument("model_id")
    i.add_argument("--variant", default=None)
    i.add_argument("--yes", action="store_true", help="accept the model license")
    a = p.parse_args()

    if a.cmd in (None, "serve"):
        import uvicorn

        from .api import app

        uvicorn.run(app, host="127.0.0.1", port=getattr(a, "port", paths.DEFAULT_PORT), log_level="warning")
    elif a.cmd == "mcp":
        from .mcp_server import main as mcp_main

        mcp_main(a.http)
    elif a.cmd == "hardware":
        from . import hardware

        print(json.dumps(hardware.detect(force=True), indent=2))
    elif a.cmd == "catalog":
        from . import catalog

        for mdl in catalog.enriched()["models"]:
            print(f"{mdl['id']:<32} {mdl['category']:<15} {mdl['verdict']['level']:<6} "
                  f"{mdl.get('recommended_variant') or '-':<10} {mdl['license']['commercial']}")
    elif a.cmd == "install":
        if not a.yes:
            print("Add --yes to accept the model's license and the AI Store disclaimer.")
            sys.exit(2)
        from . import installer, jobs

        async def go() -> None:
            job = jobs.Job("install", a.model_id)
            last = ""

            async def show() -> None:
                nonlocal last
                while True:
                    if job.message != last:
                        print(f"[{job.progress * 100:5.1f}%] {job.message}", flush=True)
                        last = job.message
                    await asyncio.sleep(1)

            t = asyncio.create_task(show())
            try:
                rec = await installer.install(a.model_id, a.variant, job)
                print(json.dumps(rec, indent=2))
            finally:
                t.cancel()

        asyncio.run(go())


if __name__ == "__main__":
    main()
