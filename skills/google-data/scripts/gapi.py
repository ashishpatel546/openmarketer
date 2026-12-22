"""Shared helper for the google-data scripts (pagespeed.py, crux.py, gsc.py, ga4.py); not run directly.

Adds what the four scripts need on top of omlib: retry with backoff on 429/5xx, a readable
hint for 401/403/429, the OAuth quota project for gcloud user credentials, date ranges,
property defaults from the client's connectors.json, and snapshot saving.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import random
import re
import sys
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import omlib  # noqa: E402

RETRY_STATUSES = {429, 500, 502, 503, 504}
_sleep = time.sleep  # tests replace this

SETUP_HINT = "see the google-data skill's references/setup.md"


def status_of(err: Exception) -> int | None:
    """HTTP status from an omlib.OMError message ('API error 404: ...'), or None."""
    m = re.match(r"API error (\d{3})", str(err))
    return int(m.group(1)) if m else None


def call(url: str, *, method: str = "GET", body: Any = None, token: str | None = None,
         params: dict[str, Any] | None = None, retries: int = 3, timeout: float = 60,
         on_429: str = "") -> Any:
    """omlib.api_json with exponential backoff on 429 and 5xx (1, 2, 4 s plus jitter).

    Errors keep omlib's 'API error NNN: message' form, so status_of() still works, with a
    short hint appended for the common auth and quota failures.
    """
    for attempt in range(retries + 1):
        try:
            return omlib.api_json(url, method=method, body=body, token=token, params=params, timeout=timeout)
        except omlib.OMError as e:
            code = status_of(e)
            daily = code == 429 and "per day" in str(e).lower()  # a daily quota won't recover in seconds
            if code in RETRY_STATUSES and attempt < retries and not daily:
                wait = 2 ** attempt + random.random() * 0.5
                print(f"API returned {code}; retrying in {wait:.1f}s", file=sys.stderr)
                _sleep(wait)
                continue
            hint = {401: " (token missing or expired: get a fresh one; " + SETUP_HINT + ")",
                    403: " (this account can't read that property or the API isn't enabled; " + SETUP_HINT + ")",
                    429: " (quota or rate limit reached; wait a minute and retry" + (f"; {on_429}" if on_429 else "")
                         + ")"}.get(code or 0, "")
            raise omlib.OMError(f"{e}{hint}") from None
    raise omlib.OMError("unreachable")  # pragma: no cover


# --------------------------------------------------------------------------- OAuth

def _adc_file() -> Path:
    if os.environ.get("CLOUDSDK_CONFIG"):
        return Path(os.environ["CLOUDSDK_CONFIG"]) / "application_default_credentials.json"
    if os.name == "nt" and os.environ.get("APPDATA"):
        return Path(os.environ["APPDATA"]) / "gcloud" / "application_default_credentials.json"
    return Path.home() / ".config" / "gcloud" / "application_default_credentials.json"


def quota_project() -> str | None:
    """Project billed for quota: OM_GOOGLE_QUOTA_PROJECT, GOOGLE_CLOUD_QUOTA_PROJECT, or, when the token
    comes from gcloud user credentials, the quota_project_id set by `set-quota-project` (only that key is read)."""
    qp = os.environ.get("OM_GOOGLE_QUOTA_PROJECT") or os.environ.get("GOOGLE_CLOUD_QUOTA_PROJECT")
    if qp:
        return qp.strip()
    if os.environ.get("OM_GOOGLE_ACCESS_TOKEN") or os.environ.get("GOOGLE_APPLICATION_CREDENTIALS"):
        return None
    try:
        data = json.loads(_adc_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if data.get("type") == "authorized_user" and isinstance(data.get("quota_project_id"), str):
        return data["quota_project_id"]
    return None


def oauth(scope: str) -> tuple[str, dict[str, str]]:
    """(token, extra query params). The quota project goes in the `$userProject` system parameter,
    the URL form of the X-Goog-User-Project header (omlib.api_json can't send extra headers)."""
    token = omlib.google_token([scope])
    qp = quota_project()
    return token, ({"$userProject": qp} if qp else {})


# --------------------------------------------------------------------------- dates

def parse_date(s: str, name: str) -> dt.date:
    try:
        return dt.date.fromisoformat(s)
    except ValueError:
        raise omlib.OMError(f"{name} must be YYYY-MM-DD, got {s!r}") from None


def date_range(start: str | None, end: str | None, days: int, lag: int,
               today: dt.date | None = None) -> tuple[dt.date, dt.date]:
    """Explicit dates, or the last `days` days ending `lag` days ago."""
    today = today or dt.date.today()
    e = parse_date(end, "--end") if end else today - dt.timedelta(days=lag)
    s = parse_date(start, "--start") if start else e - dt.timedelta(days=days - 1)
    if s > e:
        raise omlib.OMError(f"--start {s} is after --end {e}")
    return s, e


def previous_period(s: dt.date, e: dt.date, mode: str = "previous") -> tuple[dt.date, dt.date]:
    """The same-length period just before, or the same dates a year earlier (mode 'year')."""
    if mode == "year":
        def back(d: dt.date) -> dt.date:
            try:
                return d.replace(year=d.year - 1)
            except ValueError:  # 29 February
                return d.replace(year=d.year - 1, day=28)
        return back(s), back(e)
    length = (e - s).days + 1
    pe = s - dt.timedelta(days=1)
    return pe - dt.timedelta(days=length - 1), pe


# --------------------------------------------------------------------------- workspace

def connector(*keys: str) -> Any:
    """A value from the active client's connectors.json (e.g. 'google', 'search_console', 'property'), or None."""
    try:
        data = json.loads((omlib.client_dir() / "connectors.json").read_text(encoding="utf-8"))
    except (omlib.OMError, OSError, ValueError):
        return None
    for k in keys:
        if not isinstance(data, dict):
            return None
        data = data.get(k)
    return data


def save_snapshot(kind: str, data: Any) -> Path:
    """Write snapshots/google/YYYY-MM-DD-<kind>.json in the active client's folder (never holds secrets)."""
    path = omlib.client_dir() / "snapshots" / "google" / f"{omlib.today()}-{kind}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
    print(f"saved {path}", file=sys.stderr)
    return path


def output(data: Any, rows: list[dict] | None, out: str | None) -> None:
    """JSON to stdout or --out; a .csv --out gets the flat rows."""
    if out and out.endswith(".csv"):
        omlib.emit(rows if rows is not None else data, out)
    else:
        omlib.emit(data, out)
