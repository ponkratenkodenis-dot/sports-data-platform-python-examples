"""Thin, dependency-light REST client for Sports Data Platform (OpenAPI 3.1)."""

from __future__ import annotations

import os
import time
from typing import Any

import requests

DEFAULT_BASE_URL = "https://api.sportsdataplatform.me"


class SportsDataError(RuntimeError):
    """Raised when the Sports Data Platform API returns an error status."""

    def __init__(self, status_code: int, message: str, url: str) -> None:
        super().__init__(f"HTTP {status_code} for {url}: {message}")
        self.status_code = status_code
        self.url = url


class SportsDataClient:
    """Minimal authenticated client using x-api-key header auth."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 20.0,
        max_retries: int = 3,
    ) -> None:
        self.api_key = api_key or os.environ.get("SPORTS_DATA_API_KEY", "").strip()
        if not self.api_key:
            raise ValueError(
                "Missing API key. Set SPORTS_DATA_API_KEY or pass api_key=... "
                "(free Sandbox keys: https://sportsdataplatform.me/#pricing)."
            )
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.session = requests.Session()
        self.session.headers.update(
            {
                "x-api-key": self.api_key,
                "Accept": "application/json",
                "User-Agent": "sports-data-platform-python-examples/1.0",
            }
        )

    def get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        url = f"{self.base_url}/{path.lstrip('/')}"
        clean_params = {k: v for k, v in (params or {}).items() if v is not None}
        for attempt in range(1, self.max_retries + 1):
            resp = self.session.get(url, params=clean_params, timeout=self.timeout)
            if resp.status_code in (429, 500, 502, 503, 504) and attempt < self.max_retries:
                retry_after = float(resp.headers.get("Retry-After", attempt * 1.5))
                time.sleep(min(retry_after, 10.0))
                continue
            if not resp.ok:
                raise SportsDataError(resp.status_code, resp.text[:300], resp.url)
            return resp.json()
        raise SportsDataError(503, "Retries exhausted", url)
