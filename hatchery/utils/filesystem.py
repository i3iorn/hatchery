"""Filesystem utilities for Hatchery."""

from collections.abc import Iterable
from pathlib import Path


def ensure_dir(path: Path) -> None:
    """Create directory if it does not exist."""
    path.mkdir(parents=True, exist_ok=True)


def write_file(path: Path, content: str) -> None:
    """Write text to a file, creating parent directories if needed."""
    ensure_dir(path.parent)
    path.write_text(content, encoding="utf-8")


def copy_tree(src: Path, dst: Path, ignore: Iterable[str] = ()) -> None:
    """Recursively copy a directory tree."""
    for item in src.rglob("*"):
        if any(ig in item.parts for ig in ignore):
            continue
        rel = item.relative_to(src)
        target = dst / rel
        if item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.write_bytes(item.read_bytes())
