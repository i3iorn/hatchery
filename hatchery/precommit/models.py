"""Data models for pre-commit repository definitions."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PrecommitRepo:
    """Represent a single repository entry in .pre-commit-config.yaml."""

    url: str
    revision: str | None
    hook_ids: list[str]

    @property
    def name(self) -> str:
        """Return the normalized repository name."""
        return self.url.rstrip("/").split("/", maxsplit=1)[-1].lower()
