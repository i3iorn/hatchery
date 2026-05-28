"""Secure, structured logging utilities for Hatchery."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Mapping

_LOGGER_NAME = "hatchery"


@dataclass(frozen=True)
class HatcheryLogger:
    """Thin wrapper that exposes the logging API expected by the project."""

    name: str = _LOGGER_NAME

    def info(self, message: str, extra: Mapping[str, Any] | None = None) -> None:
        """Log an informational message."""
        get_logger(self.name).info(message, extra=extra)

    def success(self, message: str, extra: Mapping[str, Any] | None = None) -> None:
        """Log a success message at INFO level."""
        get_logger(self.name).info(message, extra=extra)

    def warn(self, message: str, extra: Mapping[str, Any] | None = None) -> None:
        """Log a warning message."""
        get_logger(self.name).warning(message, extra=extra)

    def error(self, message: str, extra: Mapping[str, Any] | None = None) -> None:
        """Log an error message."""
        get_logger(self.name).error(message, extra=extra)

    def debug(self, message: str, extra: Mapping[str, Any] | None = None) -> None:
        """Log a debug message."""
        get_logger(self.name).debug(message, extra=extra)


def get_logger(name: str | None = None) -> logging.Logger:
    """Return a configured logger instance.

    Args:
        name: Optional logger name. Defaults to the Hatchery root logger.

    Returns:
        A configured Logger instance.

    """
    logger_name = name or _LOGGER_NAME
    logger = logging.getLogger(logger_name)

    if not logger.handlers:
        logger.setLevel(logging.INFO)
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.propagate = False

    return logger


def log_info(message: str, extra: Mapping[str, Any] | None = None) -> None:
    """Log an informational message."""
    get_logger().info(message, extra=extra)


def log_warning(message: str, extra: Mapping[str, Any] | None = None) -> None:
    """Log a warning message."""
    get_logger().warning(message, extra=extra)


def log_error(message: str, extra: Mapping[str, Any] | None = None) -> None:
    """Log an error message."""
    get_logger().error(message, extra=extra)


def log_debug(message: str, extra: Mapping[str, Any] | None = None) -> None:
    """Log a debug message."""
    get_logger().debug(message, extra=extra)


log = HatcheryLogger()
