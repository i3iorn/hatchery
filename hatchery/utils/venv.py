"""Virtual environment helpers for Hatchery."""

import sys
from pathlib import Path

from hatchery.exceptions import ErrorCode, ProcessError, VenvError
from hatchery.utils.process import run


def create_venv(path: Path) -> Path:
    """Create a virtual environment inside the project."""
    venv_path = path / ".venv"
    command = [sys.executable, "-m", "venv", str(venv_path)]

    try:
        result = run(command, cwd=path)
    except ProcessError as exc:
        raise VenvError(
            {ErrorCode.VENV_CREATION_FAILED, ErrorCode.PROCESS_EXECUTION_FAILED},
            {
                "detail": "Failed to execute virtual environment creation command.",
                "cwd": str(path),
                "command": " ".join(command),
                **exc.data,
            },
        ) from exc

    if result.returncode != 0:
        raise VenvError(
            {ErrorCode.VENV_CREATION_FAILED, ErrorCode.PROCESS_EXIT_NON_ZERO},
            {
                "detail": "Virtual environment creation command failed.",
                "cwd": str(path),
                "command": " ".join(command),
                "exit_code": result.returncode,
                "stdout": result.stdout.strip(),
                "stderr": result.stderr.strip(),
            },
        )

    return venv_path
