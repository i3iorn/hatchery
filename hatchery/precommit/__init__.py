"""Pre-commit domain package for Hatchery.

This package contains:
- Data models for pre-commit repositories
- YAML configuration reader
- GitHub tag resolution logic
- Update orchestration
"""

from .github import fetch_latest_tag
from .models import PrecommitRepo
from .reader import PrecommitConfig
from .updater import PrecommitUpdater

__all__ = [
    "PrecommitConfig",
    "PrecommitRepo",
    "PrecommitUpdater",
    "fetch_latest_tag",
]
