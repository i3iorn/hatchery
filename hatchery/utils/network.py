"""Network utilities with security-focused defaults."""

from __future__ import annotations

from typing import Any

import requests

from hatchery.exceptions import ErrorCode, NetworkError

HTTP_OK = 200


def get_json(url: str, timeout: float = 5.0) -> dict[str, Any]:
    """Perform a GET request and return JSON data.

    Args:
        url: Target URL.
        timeout: Request timeout in seconds.

    Returns:
        Parsed JSON as a dictionary.

    Raises:
        NetworkError: If the request fails or JSON is invalid.

    """
    try:
        response = requests.get(url, timeout=timeout)
    except requests.RequestException as exc:  # pragma: no cover - network
        raise NetworkError(
            {ErrorCode.NETWORK_REQUEST_FAILED},
            {
                "detail": "Network request failed.",
                "url": url,
                "timeout": timeout,
                "error": str(exc),
            },
        ) from exc

    if response.status_code != HTTP_OK:
        raise NetworkError(
            {ErrorCode.NETWORK_RESPONSE_STATUS_ERROR},
            {
                "detail": "Network request returned an unexpected status code.",
                "url": url,
                "status_code": response.status_code,
            },
        )

    try:
        data: dict[str, Any] = response.json()
    except ValueError as exc:
        raise NetworkError(
            {ErrorCode.NETWORK_RESPONSE_INVALID},
            {
                "detail": "Network response did not contain valid JSON.",
                "url": url,
                "status_code": response.status_code,
            },
        ) from exc

    return data
