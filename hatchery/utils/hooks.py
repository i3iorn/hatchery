"""Utilities for checking and updating pre-commit hook versions."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import yaml
from packaging import version

from hatchery.exceptions import ErrorCode, HatcheryError, HookConfigError
from hatchery.utils.constants import PRECOMMIT_CONFIG
from hatchery.utils.logging import log
from hatchery.utils.network import get_json
from hatchery.utils.process import run

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PrecommitRepo:
    """Represent a single repository entry in .pre-commit-config.yaml."""

    url: str
    revision: str | None
    hook_ids: list[str]

    @property
    def name(self) -> str:  # noqa: D102
        return self.url.rstrip("/").split("/", maxsplit=1)[-1].lower()


# ---------------------------------------------------------------------------
# Configuration loader
# ---------------------------------------------------------------------------


class PrecommitConfig:
    """Load and parse the pre-commit configuration file."""

    def __init__(self, path: Path = PRECOMMIT_CONFIG) -> None:
        """Initialize with the path to the pre-commit config file."""
        self.path = path

    def load(self) -> list[PrecommitRepo]:
        """Return a list of parsed repository entries."""
        raw = self.read_yaml()
        repos = raw.get("repos", [])
        if not isinstance(repos, list):
            return []

        parsed: list[PrecommitRepo] = []
        for entry in repos:
            repo = self._parse_entry(entry)
            if repo is not None:
                parsed.append(repo)
        return parsed

    def read_yaml(self) -> dict[str, object]:
        """Read and validate the YAML configuration."""
        try:
            text = self.path.read_text(encoding="utf-8")
            return yaml.safe_load(text) or {}
        except OSError as exc:
            raise HookConfigError(
                ErrorCode.PRECOMMIT_CONFIG_READ_FAILED,
                {"details": f"Failed to read pre-commit config: {exc}"},
            ) from exc
        except yaml.YAMLError as exc:
            raise HookConfigError(
                ErrorCode.PRECOMMIT_CONFIG_INVALID,
                {"details": f"Invalid YAML in pre-commit config: {exc}"},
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


# ---------------------------------------------------------------------------
# Updater logic
# ---------------------------------------------------------------------------


class PrecommitUpdater:
    """Check and update pre-commit hook versions."""

    def __init__(self, repos: list[PrecommitRepo]) -> None:  # noqa: D107
        self.repos = repos

    @staticmethod
    def normalize_filters(filters: Iterable[str] | None) -> list[str]:
        """Normalize the provided filters (case-insensitive)."""
        return [f.lower() for f in (filters or [])]

    @staticmethod
    def latest_tag(repo_url: str) -> str | None:
        """Return the latest GitHub tag for a repo."""
        if "github.com" not in repo_url:
            return None

        try:
            owner, repo = repo_url.rstrip("/").split("/")[-2:]
            api_url = f"https://api.github.com/repos/{owner}/{repo}/tags"
            tags = get_json(api_url)
            if isinstance(tags, list) and tags and isinstance(tags[0], dict):
                return tags[0].get("name")
        except HatcheryError:
            return None
        return None

    @staticmethod
    def matches_filters(repo: PrecommitRepo, filters: list[str]) -> bool:
        """Match a repo against the provided filters (case-insensitive)."""
        if not filters:
            return True
        return any(
            f in repo.name or any(f in hook.lower() for hook in repo.hook_ids)
            for f in filters
        )

    @staticmethod
    def run_autoupdate(repo_url: str) -> bool:
        """Run pre-commit autoupdate with one safe retry."""
        command = ["pre-commit", "autoupdate", "--repo", repo_url]
        result = run(command)

        if result.returncode == 0:
            return True

        if "InvalidManifestError" in (result.stderr or ""):
            log.warn("Invalid manifest detected. Retrying after clean.")
            run(["pre-commit", "clean"])
            retry = run(command)
            return retry.returncode == 0

        log.error(f"Autoupdate failed for {repo_url}: {result.stderr}")
        return False

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def check_for_updates(self, filters: Iterable[str] | None = None) -> None:
        """Check for updates."""
        filters_norm = self.normalize_filters(filters)
        outdated: list[tuple[str, str, str, str]] = []

        for repo in self.repos:
            if not self.matches_filters(repo, filters_norm):
                continue
            if repo.revision is None:
                continue

            latest = self.latest_tag(repo.url)
            if latest and version.parse(latest) > version.parse(repo.revision):
                outdated.append(
                    (repo.url, repo.revision, ", ".join(repo.hook_ids), latest)
                )

        if not outdated:
            log.success("All matching pre-commit hooks are up to date.")
            return

        log.warn("Some pre-commit hooks have newer versions available:")
        for repo_url, current, hook_ids, latest in outdated:
            log.warn(f"{repo_url} ({hook_ids}): {current} -> {latest}")

    def update(self, filters: Iterable[str] | None = None) -> None:
        """Update pre-commit hooks."""
        filters_norm = self.normalize_filters(filters)

        for repo in self.repos:
            if not self.matches_filters(repo, filters_norm):
                continue

            if not self.run_autoupdate(repo.url):
                log.warn(f"Failed to autoupdate hooks for repo: {repo.url}")


# ---------------------------------------------------------------------------
# Public functions
# ---------------------------------------------------------------------------


def check_for_new_versions(filters: Iterable[str] | None = None) -> None:
    """Check for new versions."""
    config = PrecommitConfig()
    repos = config.load()
    updater = PrecommitUpdater(repos)
    updater.check_for_updates(filters)


def update_hooks(filters: Iterable[str] | None = None) -> None:
    """Update pre-commit hooks."""
    config = PrecommitConfig()
    repos = config.load()
    updater = PrecommitUpdater(repos)
    updater.update(filters)
