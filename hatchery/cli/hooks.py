"""Manage pre-commit hooks."""

import typer

from hatchery.utils.hooks import check_for_new_versions, update_hooks

hooks_app = typer.Typer(help="Manage pre-commit hooks.")


@hooks_app.command("update")
def update(filters: list[str] = typer.Argument(None)) -> None:  # noqa: B008
    """Update matching pre-commit hooks."""
    update_hooks(filters)


@hooks_app.command("check")
def check(filters: list[str] = typer.Argument(None)) -> None:  # noqa: B008
    """Check for newer versions of pre-commit hooks."""
    check_for_new_versions(filters)
