"""Git command helpers with structured Hatchery errors."""

from pathlib import Path

from hatchery.exceptions import ErrorCode, GitError, ProcessError
from hatchery.utils.process import run


def _run_git_command(path: Path, arguments: list[str], detail: str) -> None:
    """Run a git command and raise a structured GitError on failure."""
    try:
        result = run(["git", *arguments], cwd=path)
    except ProcessError as exc:
        raise GitError(
            {ErrorCode.GIT_COMMAND_FAILED, ErrorCode.PROCESS_EXECUTION_FAILED},
            {
                "detail": detail,
                "command": f"git {' '.join(arguments)}",
                "cwd": str(path),
                **exc.data,
            },
        ) from exc

    if result.returncode == 0:
        return

    raise GitError(
        {ErrorCode.GIT_COMMAND_FAILED, ErrorCode.PROCESS_EXIT_NON_ZERO},
        {
            "detail": detail,
            "command": f"git {' '.join(arguments)}",
            "cwd": str(path),
            "exit_code": result.returncode,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
        },
    )


def init_repo(path: Path) -> None:
    """Initialize a git repository if one does not exist."""
    if (path / ".git").exists():
        return

    try:
        result = run(["git", "init"], cwd=path)
    except ProcessError as exc:
        raise GitError(
            {ErrorCode.GIT_INIT_FAILED, ErrorCode.PROCESS_EXECUTION_FAILED},
            {
                "detail": "Failed to initialize git repository.",
                "command": "git init",
                "cwd": str(path),
                **exc.data,
            },
        ) from exc

    if result.returncode == 0:
        return

    raise GitError(
        {ErrorCode.GIT_INIT_FAILED, ErrorCode.PROCESS_EXIT_NON_ZERO},
        {
            "detail": "Failed to initialize git repository.",
            "command": "git init",
            "cwd": str(path),
            "exit_code": result.returncode,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
        },
    )


def add_all(path: Path) -> None:
    """Add all files in the given directory to the git repository."""
    _run_git_command(path, ["add", "."], "Failed to add files to git repository.")


def commit(path: Path, message: str) -> None:
    """Commit changes to the git repository."""
    _run_git_command(
        path,
        ["commit", "-m", message],
        "Failed to create git commit.",
    )
