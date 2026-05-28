"""hatchery.utils."""

from pathlib import Path

PRECOMMIT_CONFIG = (
    Path(__file__).resolve().parent.parent.parent / ".pre-commit-config.yaml"
)

__all__ = ["PRECOMMIT_CONFIG"]
