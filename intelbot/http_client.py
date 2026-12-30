from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from typing import Any

USER_AGENT = "ai-intel-bot/1.0 (+https://github.com/pastimess/ai-intel-bot)"


class HttpError(Exception):
    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


def _headers(url: str, extra: dict | None) -> dict[str, str]:
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/json, application/xml, text/xml, application/atom+xml, */*",
    }
    if extra:
        headers.update(extra)
    token = (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or "").strip()
    if token and "api.github.com" in url and "Authorization" not in headers:
        headers["Authorization"] = f"Bearer {token}"
        headers["Accept"] = "application/vnd.github+json"
    return headers


def request_bytes(
    url: str,
    *,
    headers: dict | None = None,
    timeout: float = 25,
    retries: int = 1,
    data: bytes | None = None,
    method: str | None = None,
) -> tuple[bytes, dict]:
    last: Exception | None = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(
            url,
            data=data,
            headers=_headers(url, headers),
            method=method or ("POST" if data is not None else "GET"),
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                payload = resp.read()
                info = {k.lower(): v for k, v in resp.headers.items()}
                return payload, info
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")[:280]
            last = HttpError(f"HTTP {exc.code} {url}: {body}", exc.code)
            if exc.code in (403, 429) or exc.code >= 500:
                time.sleep(1.2 * (attempt + 1))
                continue
            raise last
        except urllib.error.URLError as exc:
            last = HttpError(f"network {url}: {exc.reason}")
            time.sleep(0.8 * (attempt + 1))
    raise last or HttpError(f"failed {url}")


def request_json(url: str, **kwargs: Any) -> Any:
    raw, _headers_out = request_bytes(url, **kwargs)
    return json.loads(raw.decode("utf-8"))


def request_text(url: str, **kwargs: Any) -> str:
    raw, _headers_out = request_bytes(url, **kwargs)
    return raw.decode("utf-8", errors="replace")
