"""Compatibility façade for pre-commit hook utilities.

This module delegates to the dedicated pre-commit domain package.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from hatchery.precommit import PrecommitConfig, PrecommitUpdater

if TYPE_CHECKING:
    from collections.abc import Iterable


def check_for_new_versions(filters: Iterable[str] | None = None) -> None:
    """Check for newer versions of pre-commit hooks."""
    config = PrecommitConfig()
    repos = config.load()
    updater = PrecommitUpdater(repos)
    updater.check_for_updates(filters)


def update_hooks(filters: Iterable[str] | None = None) -> None:
    """Run pre-commit autoupdate for matching hooks."""
    config = PrecommitConfig()
    repos = config.load()
    updater = PrecommitUpdater(repos)
    updater.update(filters)
