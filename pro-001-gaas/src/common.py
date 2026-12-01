"""Shared helpers: paths, polite HTTP session, rate limiter."""
from __future__ import annotations

import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
LOGS = ROOT / "logs"

USER_AGENT = "academic-research-client/0.1 (market concentration study; low-rate, cached)"


class RateLimiter:
    """Blocks so that calls are at least `min_interval` seconds apart."""

    def __init__(self, min_interval: float):
        self.min_interval = min_interval
        self._last = 0.0

    def wait(self) -> None:
        delta = time.monotonic() - self._last
        if delta < self.min_interval:
            time.sleep(self.min_interval - delta)
        self._last = time.monotonic()


def make_session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": USER_AGENT})
    return s


def get_with_retry(session: requests.Session, url: str, *, params=None,
                   tries: int = 5, timeout: int = 60, backoff: float = 5.0):
    """GET with exponential backoff on 429/5xx/network errors."""
    last_exc: Exception | None = None
    for attempt in range(tries):
        try:
            r = session.get(url, params=params, timeout=timeout)
            if r.status_code in (429, 500, 502, 503, 504):
                wait = backoff * (2 ** attempt)
                ra = r.headers.get("Retry-After")
                if ra and ra.isdigit():
                    wait = max(wait, int(ra))
                time.sleep(wait)
                continue
            return r
        except requests.RequestException as exc:
            last_exc = exc
            time.sleep(backoff * (2 ** attempt))
    raise RuntimeError(f"GET failed after {tries} tries: {url} ({last_exc})")
