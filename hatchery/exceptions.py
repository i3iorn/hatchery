"""Custom exception types for the Hatchery project."""

# hatchery: structure.allow_classes=20  # noqa: ERA001

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType
from typing import TypeAlias

ErrorDataValue: TypeAlias = str | int | float | bool | None
ErrorData: TypeAlias = Mapping[str, ErrorDataValue]
_ERROR_CODE_REQUIRED_MESSAGE = "At least one error code is required."


class ErrorCode(StrEnum):
    """Enum for Hatchery-specific error codes."""

    EMPTY_VALUE = "empty_value"
    INVALID_PROJECT_NAME = "invalid_project_name"
    INVALID_CHARACTERS = "invalid_characters"
    TEMPLATE_RENDER_FAILED = "template_render_failed"
    GIT_INIT_FAILED = "git_init_failed"
    GIT_COMMAND_FAILED = "git_command_failed"
    HOOK_INSTALL_FAILED = "hook_install_failed"
    VENV_CREATION_FAILED = "venv_creation_failed"
    FILE_TOO_LARGE = "file_too_large"
    FILE_READ_FAILED = "file_read_failed"
    NETWORK_REQUEST_FAILED = "network_request_failed"
    NETWORK_RESPONSE_STATUS_ERROR = "network_response_status_error"
    NETWORK_RESPONSE_INVALID = "network_response_invalid"
    PROCESS_EXECUTION_FAILED = "process_execution_failed"
    PROCESS_EXIT_NON_ZERO = "process_exit_non_zero"
    PRECOMMIT_CONFIG_READ_FAILED = "precommit_config_read_failed"
    PRECOMMIT_CONFIG_INVALID = "precommit_config_invalid"
    PRECOMMIT_UPDATE_FAILED = "precommit_update_failed"


def _normalize_codes(codes: ErrorCode | Iterable[ErrorCode]) -> frozenset[ErrorCode]:
    """Return a validated, immutable error code set."""
    if isinstance(codes, ErrorCode):
        return frozenset({codes})

    normalized = frozenset(codes)
    if not normalized:
        raise ValueError(_ERROR_CODE_REQUIRED_MESSAGE)
    return normalized


def _freeze_error_data(data: ErrorData | None) -> ErrorData:
    """Return an immutable mapping of structured error details."""
    return MappingProxyType(dict(data or {}))


@dataclass(init=False, slots=True)
class HatcheryError(Exception):
    """Base class for all Hatchery-specific errors."""

    codes: frozenset[ErrorCode]
    data: ErrorData

    def __init__(
        self,
        codes: ErrorCode | Iterable[ErrorCode],
        data: ErrorData | None = None,
    ) -> None:
        """Initialize a structured Hatchery error."""
        self.codes = _normalize_codes(codes)
        self.data = _freeze_error_data(data)
        Exception.__init__(self, self.detail)

    @property
    def detail(self) -> str:
        """Return the human-readable error detail message."""
        detail = self.data.get("detail")
        return detail if isinstance(detail, str) else ""

    def __str__(self) -> str:
        """Return the string representation of the error."""
        code_list = ", ".join(sorted(code.value for code in self.codes))
        if self.detail:
            return f"{self.__class__.__name__} [{code_list}]: {self.detail}"
        return f"{self.__class__.__name__} [{code_list}]"


class ProjectNameError(HatcheryError):
    """Raised when a project name is invalid."""


class TemplateRenderError(HatcheryError):
    """Raised when template rendering fails."""


class GitError(HatcheryError):
    """Raised when git initialization fails."""


class HookInstallationError(HatcheryError):
    """Raised when pre-commit hook installation fails."""


class VenvError(HatcheryError):
    """Raised when virtual environment creation fails."""


class FileTooLargeError(HatcheryError):
    """Raised when a file exceeds the allowed size."""


class FileReadError(HatcheryError):
    """Raised when a file cannot be read."""


class NetworkError(HatcheryError):
    """Raised when a network operation fails."""


class ProcessError(HatcheryError):
    """Raised when a subprocess operation fails."""


class HookConfigError(HatcheryError):
    """Raised when pre-commit configuration is invalid."""
