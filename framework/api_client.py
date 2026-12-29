"""Thin, test-friendly wrapper around `requests`.

Centralises base-URL handling, timeouts and request/response logging so
test modules read as plain Arrange/Act/Assert instead of HTTP plumbing.
"""
import logging

import requests

log = logging.getLogger("api_client")


class ApiResponse:
    """Small wrapper that keeps the bits tests care about together."""

    def __init__(self, raw: requests.Response):
        self.raw = raw
        self.status_code = raw.status_code
        self.headers = raw.headers
        try:
            self.json = raw.json()
        except ValueError:
            self.json = None
        self.text = raw.text

    def __repr__(self):  # pragma: no cover - debugging aid
        return f"<ApiResponse {self.status_code} {self.text[:120]!r}>"


class ApiClient:
    def __init__(self, base_url: str, timeout: float = 10.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    def _request(self, method, path, **kwargs):
        url = f"{self.base_url}{path}"
        log.info("%s %s", method, url)
        resp = self.session.request(method, url, timeout=self.timeout, **kwargs)
        log.info("-> %s %s", resp.status_code, resp.text[:200])
        return ApiResponse(resp)

    def get(self, path, **kwargs):
        return self._request("GET", path, **kwargs)

    def post(self, path, json=None, **kwargs):
        return self._request("POST", path, json=json, **kwargs)

    def put(self, path, json=None, **kwargs):
        return self._request("PUT", path, json=json, **kwargs)

    def delete(self, path, **kwargs):
        return self._request("DELETE", path, **kwargs)
