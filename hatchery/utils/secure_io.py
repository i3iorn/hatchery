"""Secure file I/O helpers with size limits and safe decoding."""

from __future__ import annotations

from typing import TYPE_CHECKING

from hatchery.exceptions import ErrorCode, FileReadError, FileTooLargeError

if TYPE_CHECKING:
    from pathlib import Path


def read_text_safe(path: Path, max_bytes: int | None = None) -> str:
    """Read a text file safely with optional size limit.

    Args:
        path: Path to the file.
        max_bytes: Optional maximum allowed file size in bytes.

    Returns:
        The file contents as a string.

    Raises:
        FileTooLargeError: If the file exceeds the allowed size.
        FileReadError: If the file cannot be read.

    """
    try:
        if max_bytes is not None and path.stat().st_size > max_bytes:
            raise FileTooLargeError(
                {ErrorCode.FILE_TOO_LARGE},
                {
                    "detail": "File exceeds the configured maximum size.",
                    "path": str(path),
                    "max_bytes": max_bytes,
                },
            )
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:  # pragma: no cover - OS-specific
        raise FileReadError(
            {ErrorCode.FILE_READ_FAILED},
            {
                "detail": "Failed to read file from disk.",
                "path": str(path),
                "error": str(exc),
            },
        ) from exc
