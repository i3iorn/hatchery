"""Custom exception types for the Hatchery project."""

from __future__ import annotations


class HatcheryError(Exception):
    """Base class for all Hatchery-specific errors."""


class ProjectNameError(HatcheryError):
    """Raised when a project name is invalid."""


class TemplateRenderError(HatcheryError):
    """Raised when template rendering fails."""


class GitError(HatcheryError):
    """Raised when git operations fail."""


class HookInstallationError(HatcheryError):
    """Raised when pre-commit hook installation fails."""


class VenvError(HatcheryError):
    """Raised when virtual environment creation fails."""
