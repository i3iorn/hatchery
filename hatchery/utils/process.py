"""Subprocess helpers with consistent, secure defaults."""

from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING

from hatchery.exceptions import ErrorCode, ProcessError

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path


def _command_text(cmd: list[str]) -> str:
    """Return a deterministic string representation of a subprocess command."""
    return " ".join(cmd)


def run(
    cmd: Iterable[str],
    cwd: Path | None = None,
    *,
    check: bool = False,
) -> subprocess.CompletedProcess[str]:
    """Run a subprocess command with safe defaults.

    Args:
        cmd: Command and arguments as an iterable of strings.
        cwd: Optional working directory.
        check: Whether to raise on non-zero exit code.

    Returns:
        The completed process.

    Raises:
        ProcessError: If check is True and the command fails.

    """
    command = list(cmd)
    command_text = _command_text(command)

    try:
        result = subprocess.run(  # noqa: S603
            command,
            cwd=str(cwd) if cwd is not None else None,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as exc:  # pragma: no cover - OS-specific
        raise ProcessError(
            {ErrorCode.PROCESS_EXECUTION_FAILED},
            {
                "detail": "Failed to execute subprocess command.",
                "command": command_text,
                "cwd": str(cwd) if cwd is not None else "",
                "os_error": str(exc),
            },
        ) from exc

    if check and result.returncode != 0:
        raise ProcessError(
            {ErrorCode.PROCESS_EXIT_NON_ZERO},
            {
                "detail": "Subprocess exited with a non-zero status code.",
                "command": command_text,
                "cwd": str(cwd) if cwd is not None else "",
                "exit_code": result.returncode,
                "stdout": result.stdout.strip(),
                "stderr": result.stderr.strip(),
            },
        )

    return result
