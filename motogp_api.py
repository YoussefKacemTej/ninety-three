"""Thin client for the public MotoGP results API (the one motogp.com itself uses).

No key needed. Every response is cached on disk in .cache/api/, so building the
career dataset a second time costs almost nothing and finished seasons never change.
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

import requests

BASE = "https://api.motogp.pulselive.com/motogp"
CACHE = Path(__file__).with_name(".cache") / "api"

_session = requests.Session()
_session.headers["User-Agent"] = "motogp-career-dashboard/0.1"


class MotoGPDataError(RuntimeError):
    pass


def get(path: str, *, fresh: bool = False, **params) -> dict | list:
    """GET BASE/path with params, cached on disk unless fresh=True."""
    url = f"{BASE}/{path.strip('/')}"
    key = hashlib.sha1((url + json.dumps(params, sort_keys=True)).encode()).hexdigest()[:20]
    file = CACHE / f"{key}.json"
    if file.exists() and not fresh:
        return json.loads(file.read_text(encoding="utf-8"))

    for attempt in range(7):
        try:
            resp = _session.get(url, params=params, timeout=30)
        except requests.RequestException as e:
            if attempt == 6:
                raise MotoGPDataError(f"Network error for {path}: {e}") from e
            time.sleep(1.5 * (attempt + 1))
            continue
        if resp.status_code in (429, 500, 502, 503, 504):
            time.sleep(3 * (attempt + 1))
            continue
        if resp.status_code == 404:
            raise MotoGPDataError(f"Not found: {path}")
        resp.raise_for_status()
        resp.encoding = "utf-8"
        data = resp.json()
        CACHE.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return data
    raise MotoGPDataError(f"The MotoGP API kept failing for {path}, try again in a minute.")


def clean(name: str | None) -> str:
    """Category names come back as 'MotoGP™' or double-encoded 'MotoGPâ„¢'."""
    return (name or "").replace("â„¢", "").replace("™", "").strip()


# ---------- endpoints ----------

def seasons() -> dict[int, str]:
    return {s["year"]: s["id"] for s in get("v1/results/seasons", fresh=True)}


def categories(season_id: str) -> list[dict]:
    return get("v1/results/categories", seasonUuid=season_id)


def events(season_id: str, fresh: bool = False) -> list[dict]:
    evs = get("v1/results/events", fresh=fresh, seasonUuid=season_id, isFinished="true")
    return sorted((e for e in evs if not e.get("test")), key=lambda e: e["date_start"])


def sessions(event_id: str, category_id: str, fresh: bool = False) -> list[dict]:
    return get("v1/results/sessions", fresh=fresh, eventUuid=event_id, categoryUuid=category_id)


def classification(session_id: str, fresh: bool = False) -> dict:
    return get(f"v1/results/session/{session_id}/classification", fresh=fresh, test="false")


def world_standings(season_id: str, category_id: str, fresh: bool = False) -> list[dict]:
    d = get("v2/results/world-standings", fresh=fresh, season=season_id, category=category_id, type="RIDER")
    return (d.get("classification") or {}).get("rider") or []


def rider(rider_uuid: str) -> dict:
    return get(f"v1/riders/{rider_uuid}")


def rider_stats(legacy_id: int) -> dict:
    return get(f"v1/riders/{legacy_id}/stats", fresh=True)


_ALIVE = CACHE.parent / "alive.json"


def alive(urls: list[str]) -> set[str]:
    """Which image URLs actually load (some photos listed by the API are gone). Cached."""
    known = json.loads(_ALIVE.read_text(encoding="utf-8")) if _ALIVE.exists() else {}
    todo = [u for u in set(urls) if u and u not in known]

    def check(u: str) -> tuple[str, bool]:
        try:
            return u, _session.head(u, timeout=20, allow_redirects=True).status_code == 200
        except requests.RequestException:
            return u, False

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as pool:
        known.update(dict(pool.map(check, todo)))
    _ALIVE.parent.mkdir(parents=True, exist_ok=True)
    _ALIVE.write_text(json.dumps(known), encoding="utf-8")
    return {u for u in urls if known.get(u)}
