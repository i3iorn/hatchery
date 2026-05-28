"""GitHub tag resolution for pre-commit repositories."""

from __future__ import annotations

from hatchery.exceptions import HatcheryError
from hatchery.utils.network import get_json


def fetch_latest_tag(repo_url: str) -> str | None:
    """Return the latest GitHub tag for a repo, or None if unavailable."""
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
