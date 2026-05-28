"""CLI commands for managing pre-commit hooks."""

from __future__ import annotations

import typer

from hatchery.precommit import PrecommitConfig, PrecommitUpdater

hooks_app = typer.Typer(help="Manage pre-commit hooks.")


def _build_updater() -> PrecommitUpdater:
    """Return a configured PrecommitUpdater instance."""
    config = PrecommitConfig()
    repos = config.load()
    return PrecommitUpdater(repos)


@hooks_app.command("update")
def update(filters: list[str] = typer.Argument(None)) -> None:  # noqa: B008
    """Update matching pre-commit hooks."""
    updater = _build_updater()
    updater.update(filters)


@hooks_app.command("check")
def check(filters: list[str] = typer.Argument(None)) -> None:  # noqa: B008
    """Check for newer versions of pre-commit hooks."""
    updater = _build_updater()
    updater.check_for_updates(filters)
