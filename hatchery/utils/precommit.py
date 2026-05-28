"""Pre-commit installation helpers with structured Hatchery errors."""

from pathlib import Path

from hatchery.exceptions import ErrorCode, HookInstallationError, ProcessError
from hatchery.utils.process import run


def install_hooks(path: Path) -> None:
    """Install pre-commit hooks inside the project."""
    try:
        result = run(["pre-commit", "install"], cwd=path)
    except ProcessError as exc:
        raise HookInstallationError(
            {ErrorCode.HOOK_INSTALL_FAILED, ErrorCode.PROCESS_EXECUTION_FAILED},
            {
                "detail": "Failed to execute pre-commit installation command.",
                "cwd": str(path),
                "command": "pre-commit install",
                **exc.data,
            },
        ) from exc

    if result.returncode == 0:
        return

    raise HookInstallationError(
        {ErrorCode.HOOK_INSTALL_FAILED, ErrorCode.PROCESS_EXIT_NON_ZERO},
        {
            "detail": "Failed to install pre-commit hooks.",
            "cwd": str(path),
            "command": "pre-commit install",
            "exit_code": result.returncode,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
        },
    )
