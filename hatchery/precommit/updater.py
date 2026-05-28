"""Pre-commit hook update orchestration."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from packaging import version

from hatchery.utils.logging import log
from hatchery.utils.process import run

from .github import fetch_latest_tag

if TYPE_CHECKING:
    from collections.abc import Iterable

    from .models import PrecommitRepo


@dataclass(slots=True)
class PrecommitUpdater:
    """Check and update pre-commit hook versions."""

    repos: list[PrecommitRepo]

    @staticmethod
    def normalize_filters(filters: Iterable[str] | None) -> list[str]:
        """Normalize the provided filters (case-insensitive)."""
        return [f.lower() for f in (filters or [])]

    @staticmethod
    def matches_filters(repo: PrecommitRepo, filters: list[str]) -> bool:
        """Return True if a repo matches the provided filters."""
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
        """Check for newer versions of pre-commit hooks."""
        filters_norm = self.normalize_filters(filters)
        outdated: list[tuple[str, str, str, str]] = []

        for repo in self.repos:
            if not self.matches_filters(repo, filters_norm):
                continue
            if repo.revision is None:
                continue

            latest = fetch_latest_tag(repo.url)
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
        """Run pre-commit autoupdate for matching hooks."""
        filters_norm = self.normalize_filters(filters)

        for repo in self.repos:
            if not self.matches_filters(repo, filters_norm):
                continue

            if not self.run_autoupdate(repo.url):
                log.warn(f"Failed to autoupdate hooks for repo: {repo.url}")
