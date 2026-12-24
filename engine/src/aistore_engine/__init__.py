"""AI Store engine: catalog, hardware tiers, installs, runtimes, pipelines, MCP."""

__version__ = "0.1.0"


def main() -> None:
    from .cli import main as cli_main

    cli_main()
