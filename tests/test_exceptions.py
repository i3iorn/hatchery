"""Tests for the structured Hatchery exception contract."""

# ruff: noqa: S101

from __future__ import annotations

import pytest

from hatchery.exceptions import ErrorCode, ProcessError, ProjectNameError


def test_hatchery_error_normalizes_single_code_and_detail() -> None:
    """A single error code should normalize into an immutable frozenset."""
    error = ProjectNameError(
        ErrorCode.INVALID_PROJECT_NAME,
        {
            "detail": "Project name is invalid.",
            "project_name": "bad name",
        },
    )

    assert error.codes == frozenset({ErrorCode.INVALID_PROJECT_NAME})
    assert error.detail == "Project name is invalid."
    assert error.data["project_name"] == "bad name"
    assert "invalid_project_name" in str(error)


def test_hatchery_error_uses_immutable_detail_mapping() -> None:
    """Structured exception details should be stored in an immutable mapping."""
    error = ProcessError(
        {ErrorCode.GIT_COMMAND_FAILED, ErrorCode.PROCESS_EXIT_NON_ZERO},
        {"detail": "Command failed.", "exit_code": 2},
    )

    assert error.codes == frozenset(
        {ErrorCode.GIT_COMMAND_FAILED, ErrorCode.PROCESS_EXIT_NON_ZERO}
    )

    with pytest.raises(TypeError):
        error.data["stdout"] = "unexpected"
