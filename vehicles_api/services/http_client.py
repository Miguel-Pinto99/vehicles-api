from typing import Any

import requests

DEFAULT_TIMEOUT_SECONDS = 10


class HTTPClient:
    """Small JSON client for external services."""

    def __init__(self, base_url: str, timeout: float = DEFAULT_TIMEOUT_SECONDS) -> None:
        self.base_url = base_url
        self.timeout = timeout

    def get(self, endpoint: str, params: dict[str, str] | None = None) -> Any:
        """Return the decoded JSON body.

        Raises requests.RequestException on network, HTTP or JSON errors.
        """
        response = requests.get(
            f"{self.base_url}{endpoint}",
            params=params,
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()
