"""Tests for structured exception usage across Hatchery modules."""

# ruff: noqa: S101, PLR2004

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

import pytest

from hatchery.exceptions import ErrorCode, FileReadError, ProcessError, ProjectNameError
from hatchery.generator.generate import _validate_project_name
from hatchery.utils.process import run
from hatchery.utils.secure_io import read_text_safe

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize(
    ("name", "expected_codes"),
    [
        ("", {ErrorCode.INVALID_PROJECT_NAME, ErrorCode.EMPTY_VALUE}),
        (
            "bad name",
            {ErrorCode.INVALID_PROJECT_NAME, ErrorCode.INVALID_CHARACTERS},
        ),
    ],
)
def test_validate_project_name_raises_structured_errors(
    name: str,
    expected_codes: set[ErrorCode],
) -> None:
    """Project-name validation should attach specific classification tags."""
    with pytest.raises(ProjectNameError) as error_info:
        _validate_project_name(name)

    assert error_info.value.codes == frozenset(expected_codes)
    assert "project_name" in error_info.value.data


def test_read_text_safe_raises_file_read_error_for_missing_file(tmp_path: Path) -> None:
    """Missing files should raise FileReadError with structured path details."""
    missing_file = tmp_path / "missing.txt"

    with pytest.raises(FileReadError) as error_info:
        read_text_safe(missing_file)

    assert error_info.value.codes == frozenset({ErrorCode.FILE_READ_FAILED})
    assert error_info.value.data["path"] == str(missing_file)


def test_run_raises_structured_process_error_on_non_zero_exit() -> None:
    """Process helpers should surface non-zero exits through ProcessError tags."""
    with pytest.raises(ProcessError) as error_info:
        run([sys.executable, "-c", "import sys; sys.exit(3)"], check=True)

    assert error_info.value.codes == frozenset({ErrorCode.PROCESS_EXIT_NON_ZERO})
    assert error_info.value.data["exit_code"] == 3
