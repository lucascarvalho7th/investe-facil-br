"""HTTP helpers: one polite session, retries with backoff, an on-disk cache and robots.txt checks.

Every request identifies itself honestly with USER_AGENT. We never disguise the client
or try to get around anti-bot protection: when a site refuses us, we record that and move on.
"""

from __future__ import annotations

import logging
import time
import urllib.robotparser
from pathlib import Path
from urllib.parse import urlsplit

import requests

log = logging.getLogger(__name__)

PROJECT_URL = "https://github.com/lucascarvalho7th/investe-facil-br"
USER_AGENT = f"investe-facil-br/0.1 (+{PROJECT_URL})"

_session: requests.Session | None = None


def session() -> requests.Session:
    global _session
    if _session is None:
        _session = requests.Session()
        _session.headers["User-Agent"] = USER_AGENT
    return _session


class FetchError(RuntimeError):
    """Raised when a resource cannot be downloaded."""


def get(url: str, *, params: dict | None = None, timeout: float = 60, retries: int = 3, stream: bool = False):
    """GET with retries on network errors and 429/5xx (honouring Retry-After)."""
    delay = 2.0
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            resp = session().get(url, params=params, timeout=timeout, stream=stream)
        except requests.RequestException as exc:  # network error
            last_error = exc
        else:
            if resp.status_code == 200:
                return resp
            if resp.status_code not in (429, 500, 502, 503, 504):
                raise FetchError(f"{url} -> HTTP {resp.status_code}")
            last_error = FetchError(f"{url} -> HTTP {resp.status_code}")
            retry_after = resp.headers.get("Retry-After", "")
            if retry_after.isdigit():
                delay = max(delay, float(retry_after))
        if attempt < retries:
            log.info("retrying %s in %.0fs (%s)", url, delay, last_error)
            time.sleep(delay)
            delay *= 2
    raise FetchError(str(last_error))


def download_cached(url: str, dest: Path, *, max_age_hours: float | None = None, timeout: float = 300) -> Path:
    """Download `url` to `dest` unless a fresh enough copy already exists.

    max_age_hours=None means the file never expires (use it for closed historical periods).
    """
    if dest.exists() and dest.stat().st_size > 0:
        age_h = (time.time() - dest.stat().st_mtime) / 3600
        if max_age_hours is None or age_h < max_age_hours:
            log.debug("cache hit %s", dest.name)
            return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    log.info("downloading %s", url)
    resp = get(url, timeout=timeout, stream=True)
    with open(tmp, "wb") as fh:
        for chunk in resp.iter_content(chunk_size=1 << 20):
            fh.write(chunk)
    tmp.replace(dest)
    return dest


_robots_cache: dict[str, urllib.robotparser.RobotFileParser | None] = {}


def robots_allows(url: str) -> tuple[bool, str]:
    """Check robots.txt for our user agent. Returns (allowed, reason).

    Follows the robots.txt convention: 401/403 on robots.txt means "disallow everything",
    a 404 means "allow everything". Any other failure is treated as "not allowed" to stay safe.
    """
    parts = urlsplit(url)
    base = f"{parts.scheme}://{parts.netloc}"
    if base not in _robots_cache:
        rp = urllib.robotparser.RobotFileParser()
        try:
            resp = session().get(f"{base}/robots.txt", timeout=30)
        except requests.RequestException as exc:
            log.info("robots.txt unreachable for %s: %s", base, exc)
            _robots_cache[base] = None
        else:
            if resp.status_code in (401, 403):
                rp.disallow_all = True
            elif resp.status_code >= 400:
                rp.allow_all = True
            else:
                rp.parse(resp.text.splitlines())
            _robots_cache[base] = rp
    rp = _robots_cache[base]
    if rp is None:
        return False, "robots.txt inacessível (site bloqueia ou está fora do ar)"
    if rp.can_fetch(USER_AGENT, url):
        return True, "permitido pelo robots.txt"
    return False, "bloqueado pelo robots.txt / proteção anti-robô do site"
