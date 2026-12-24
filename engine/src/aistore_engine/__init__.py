"""AI Store engine: catalog, hardware tiers, installs, runtimes, pipelines, MCP."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("aistore-engine") or "0.0.0+dev"  # single source: engine/pyproject.toml
except PackageNotFoundError:  # running from a source tree without an install
    __version__ = "0.0.0+dev"


def main() -> None:
    from .cli import main as cli_main

    cli_main()
