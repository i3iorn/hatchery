"""YAML configuration reader for pre-commit repositories."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import yaml

from hatchery.exceptions import ErrorCode, HookConfigError
from hatchery.utils.constants import PRECOMMIT_CONFIG

from .models import PrecommitRepo

if TYPE_CHECKING:
    from pathlib import Path


@dataclass(slots=True)
class PrecommitConfig:
    """Load and parse the pre-commit configuration file."""

    path: Path = PRECOMMIT_CONFIG

    def load(self) -> list[PrecommitRepo]:
        """Return a list of parsed repository entries."""
        raw = self._read_yaml()
        repos = raw.get("repos", [])

        if not isinstance(repos, list):
            return []

        parsed: list[PrecommitRepo] = []
        for entry in repos:
            repo = self._parse_entry(entry)
            if repo is not None:
                parsed.append(repo)

        return parsed

    def _read_yaml(self) -> dict[str, str | int | float | dict[str, str] | list[str]]:
        """Read and validate the YAML configuration."""
        try:
            text = self.path.read_text(encoding="utf-8")
            return yaml.safe_load(text) or {}
        except OSError as exc:
            raise HookConfigError(
                ErrorCode.PRECOMMIT_CONFIG_READ_FAILED,
                {
                    "detail": "Failed to read pre-commit configuration.",
                    "path": str(self.path),
                    "error": str(exc),
                },
            ) from exc
        except yaml.YAMLError as exc:
            raise HookConfigError(
                ErrorCode.PRECOMMIT_CONFIG_INVALID,
                {
                    "detail": "Invalid YAML in pre-commit configuration.",
                    "path": str(self.path),
                    "error": str(exc),
                },
            ) from exc

    @staticmethod
    def _parse_entry(entry: object) -> PrecommitRepo | None:
        """Convert a raw YAML entry into a PrecommitRepo."""
        if not isinstance(entry, dict):
            return None

        url = entry.get("repo")
        revision = entry.get("rev")
        hooks = entry.get("hooks", [])

        if not isinstance(url, str) or not isinstance(hooks, list):
            return None

        hook_ids = [
            h.get("id", "")
            for h in hooks
            if isinstance(h, dict) and isinstance(h.get("id"), str)
        ]

        return PrecommitRepo(
            url=url,
            revision=revision if isinstance(revision, str) else None,
            hook_ids=hook_ids,
        )
