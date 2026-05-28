"""Hatchery CLI entry point."""

from __future__ import annotations

import sys
from shutil import which

import typer

from hatchery.cli.hooks import hooks_app
from hatchery.exceptions import HatcheryError
from hatchery.generator.generate import generate_project
from hatchery.utils.logging import log

app = typer.Typer(help="Hatchery project generator CLI.")
app.add_typer(hooks_app, name="hooks")


@app.command()
def make(
    name: str,
    git: bool = typer.Option(True, help="Initialize git repo"),  # noqa: FBT001, FBT003
    hooks: bool = typer.Option(  # noqa: FBT001
        True,  # noqa: FBT003
        help="Install pre-commit hooks",
    ),
    venv: bool = typer.Option(  # noqa: FBT001
        False,  # noqa: FBT003
        help="Create a virtual environment",
    ),
) -> None:
    """Create a new project with the given name."""
    log.info(f"Creating project '{name}'...")
    try:
        generate_project(name, git=git, hooks=hooks, venv=venv)
    except HatcheryError as exc:
        log.error(str(exc))
        raise typer.Exit(code=1) from exc
    log.success(f"Project '{name}' created.")


@app.command()
def doctor() -> None:
    """Diagnose common project issues."""
    checks = {
        "git": which("git") is not None,
        "pre-commit": which("pre-commit") is not None,
        "python >= 3.11": sys.version_info >= (3, 11),
    }

    for label, ok in checks.items():
        log.info(f"Checking '{label}'...")
        if ok:
            log.success(f"'{label}' is ok.")
        else:
            log.error(f"'{label}' is not ok.")
