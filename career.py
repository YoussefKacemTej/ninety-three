"""Loads data/career.json and shapes it into the tables the dashboard draws from."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import pandas as pd

DATA = Path(__file__).with_name("data") / "career.json"

STATUS = {
    "INSTND": "Finished", "FINISHEDTHRUPITS": "Finished", "OUTSTND": "DNF", "NOTFINISHFIRST": "DNF",
    "NOTSTARTED": "DNS", "NOTONRESTARTGRID": "DNS", "DISQUALIFIED": "DSQ", "EXCLUDED": "Excluded",
}


@lru_cache(maxsize=1)
def raw() -> dict:
    if not DATA.exists():
        raise FileNotFoundError("data/career.json is missing. Run:  python build_data.py")
    return json.loads(DATA.read_text(encoding="utf-8"))


def me() -> str:
    return raw()["rider"]["id"]


def category_of() -> dict[int, str]:
    return {s["year"]: s["category"] for s in raw()["seasons"]}


_SMALL = {"e", "von", "of", "the", "de", "del", "della", "la", "di", "do", "da", "des", "du", "y", "and", "dell'"}


def nice_event(name: str) -> str:
    """'Gran Premio De España' -> 'Gran Premio de España'."""
    words = (name or "").split()
    words = ["TT" if w == "Tt" else w for w in words]
    def low(i, w):
        if i == 0:
            return w
        head, apo, tail = w.partition("'")
        if apo and tail and head.lower() in ("d", "dell"):  # Dell'Emilia -> dell'Emilia
            return head.lower() + "'" + tail
        return w.lower() if w.lower() in _SMALL else w
    return " ".join(low(i, w) for i, w in enumerate(words))


@lru_cache(maxsize=1)
def results() -> pd.DataFrame:
    """Every classified rider of every race and sprint he was part of: one row each."""
    rows = []
    cat = category_of()
    for r in raw()["races"]:
        meta = {k: r[k] for k in ("year", "round", "session", "event", "short", "circuit", "place", "country",
                                  "country_name", "date", "condition", "pole_id", "pdf", "partial")}
        meta["category"] = cat.get(r["year"])
        meta["fl_id"] = (r.get("fastest_lap") or {}).get("id")
        for x in r["results"]:
            x = {("nationality" if k == "country" else k): v for k, v in x.items()}  # keep the event's country
            rows.append({**meta, **x})
    df = pd.DataFrame(rows)
    df["position"] = pd.to_numeric(df["position"], errors="coerce")
    df["grid"] = pd.to_numeric(df["grid"], errors="coerce")
    df["points"] = pd.to_numeric(df["points"], errors="coerce").fillna(0)
    df["result"] = df["status"].map(STATUS).fillna("Finished")
    df.loc[df["position"].isna() & (df["result"] == "Finished"), "result"] = "DNF"
    df["date"] = pd.to_datetime(df["date"])
    df["rider"] = df["rider"].str.strip()
    df["event"] = df["event"].map(nice_event)
    df["place"] = df["place"].str.strip()
    return df


@lru_cache(maxsize=1)
def races() -> pd.DataFrame:
    """One row per race/sprint session: winner, pole, and his own result (or absence)."""
    df = results()
    keys = ["year", "round", "session"]
    info = df.drop_duplicates(keys)[keys + ["event", "short", "circuit", "place", "country", "country_name",
                                            "date", "category", "pole_id", "fl_id", "pdf", "partial", "condition"]]
    win = df[df["position"] == 1][keys + ["rider", "id", "constructor"]].rename(
        columns={"rider": "winner", "id": "winner_id", "constructor": "winner_constructor"})
    mine = df[df["id"] == me()][keys + ["position", "grid", "points", "result", "time", "gap", "team",
                                        "constructor", "number", "laps"]]
    out = info.merge(win, on=keys, how="left").merge(mine, on=keys, how="left")
    out["result"] = out["result"].fillna("Absent")
    out.loc[out["result"] == "DNS", "points"] = out.loc[out["result"] == "DNS", "points"].fillna(0)
    out["pole"] = out["pole_id"] == me()
    out["fastest_lap"] = out["fl_id"] == me()
    out["started"] = ~out["result"].isin(["Absent", "DNS"])
    out["win"] = out["position"] == 1
    out["podium"] = out["position"] <= 3
    return out.sort_values(["date", "session"], ascending=[True, False]).reset_index(drop=True)


def gp() -> pd.DataFrame:
    """Grands Prix only (no sprints)."""
    r = races()
    return r[r["session"] == "RAC"].reset_index(drop=True)


@lru_cache(maxsize=1)
def standings() -> pd.DataFrame:
    rows = [{"year": s["year"], "category": s["category"], **x} for s in raw()["seasons"] for x in s["standings"]]
    df = pd.DataFrame(rows)
    df["rider"] = df["rider"].str.strip()
    return df


@lru_cache(maxsize=1)
def seasons() -> pd.DataFrame:
    """His season-by-season record."""
    g, r, st = gp(), races(), standings()
    steps = {c["season"]: c for c in raw()["rider"]["career"]}
    rows = []
    for y, cat in category_of().items():
        sub = g[g["year"] == y]
        spr = r[(r["year"] == y) & (r["session"] == "SPR")]
        mine = st[(st["year"] == y) & (st["id"] == me())]
        started = sub[sub["started"]]
        rows.append({
            "year": y, "category": cat, "team": steps.get(y, {}).get("team"),
            "constructor": started["constructor"].mode().iat[0] if started["constructor"].notna().any() else None,
            "position": int(mine["position"].iat[0]) if len(mine) and pd.notna(mine["position"].iat[0]) else None,
            "points": float(mine["points"].iat[0]) if len(mine) else 0.0,
            "races": len(sub), "starts": int(sub["started"].sum()), "wins": int(sub["win"].sum()),
            "podiums": int(sub["podium"].sum()), "poles": int(sub["pole"].sum()),
            "fastest_laps": int(sub["fastest_lap"].sum()), "dnf": int((sub["result"] == "DNF").sum()),
            "absent": int((sub["result"] == "Absent").sum()),
            "sprint_wins": int(spr["win"].sum()), "sprint_podiums": int(spr["podium"].sum()),
            "avg_finish": started["position"].mean(),
        })
    df = pd.DataFrame(rows)
    df["champion"] = df["position"] == 1
    df["win_rate"] = (df["wins"] / df["starts"].where(df["starts"] > 0)).fillna(0)
    return df


def photo_for(year: int | None = None) -> dict:
    """His profile cut-out / bike shot for a season (nearest season with one if none)."""
    career = raw()["rider"]["career"]
    if year is None:
        year = max(c["season"] for c in career)
    by = sorted(career, key=lambda c: (abs(c["season"] - year), -c["season"]))
    exact = next((c for c in career if c["season"] == year), {})
    return {"photo": exact.get("photo"), "bike": exact.get("bike"), "helmet": exact.get("helmet"),
            "pkey": exact.get("pkey"), "photo_exact": exact.get("photo_exact", False),
            "nearest_photo": next((c["photo"] for c in by if c.get("photo")), None),
            "team": exact.get("team"), "number": exact.get("number", 93)}


def rider_info(rid: str) -> dict:
    return raw()["riders"].get(rid) or {}


def streaks(col: str, df: pd.DataFrame | None = None) -> tuple[int, str, str]:
    """Longest run of consecutive starts with `col` true: (length, from event, to event)."""
    df = (gp() if df is None else df)
    df = df[df["started"]]
    best, cur, start_i, best_span = 0, 0, 0, (None, None)
    rows = df.to_dict("records")
    for i, r in enumerate(rows):
        if r[col]:
            if cur == 0:
                start_i = i
            cur += 1
            if cur > best:
                best, best_span = cur, (rows[start_i], r)
        else:
            cur = 0
    if not best:
        return 0, "", ""
    a, b = best_span
    return best, f"{a['event']} {a['year']}", f"{b['event']} {b['year']}"


def head_to_head(rival: str, df: pd.DataFrame | None = None) -> pd.DataFrame:
    """Races both started, one row each with both finishing positions (NaN = didn't finish)."""
    res = results() if df is None else df
    a = res[res["id"] == me()]
    b = res[res["id"] == rival]
    keys = ["year", "round", "session"]
    m = a.merge(b, on=keys, suffixes=("", "_r"))
    m = m[~m["result"].isin(["DNS"]) & ~m["result_r"].isin(["DNS"])]
    big = 999
    mp, rp = m["position"].fillna(big), m["position_r"].fillna(big)
    m["mm_ahead"] = (mp < rp) | ((mp == big) & (rp == big) & (m["laps"].fillna(0) > m["laps_r"].fillna(0)))
    m["both_out"] = (mp == big) & (rp == big)
    return m.sort_values("date")
