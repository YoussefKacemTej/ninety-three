"""Download Marc Márquez's whole Grand Prix career into data/career.json.

    python build_data.py            # uses the disk cache where it can
    python build_data.py --fresh    # re-download the newest season too

Every race and sprint he entered (125cc 2008 to MotoGP), with the full classification,
the grid worked out from qualifying, pole and fastest lap, plus each season's
championship table and his official career statistics.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import motogp_api as api
import portraits

RIDER_UUID = "23e50438-a657-4fb0-a190-3262b5472f29"
RIDER_LEGACY = 7444
OUT = Path(__file__).with_name("data") / "career.json"
WORKERS = 4

# Races the API lists without a classification. Only his own result is filled in (it is in
# his official win count); the race is flagged "partial" and links to the official PDF.
PATCHES = {
    (2010, "POR", "RAC"): {"id": RIDER_UUID, "rider": "Marc Marquez", "number": 93, "country": "ES",
                           "team": "Red Bull Ajo Motorsport", "constructor": "Derbi", "position": 1,
                           "points": 25, "time": None, "gap": "0.000", "laps": None, "status": "INSTND"},
}


def lap_seconds(t: str | None) -> float | None:
    if not t:
        return None
    try:
        parts = [float(p) for p in t.split(":")]
    except ValueError:
        return None
    s = 0.0
    for p in parts:
        s = s * 60 + p
    return s


def rider_row(x: dict) -> dict:
    r = x.get("rider") or {}
    return {
        "id": r.get("riders_api_uuid") or r.get("riders_id") or r.get("id"),
        "rider": r.get("full_name"),
        "number": r.get("number"),
        "country": (r.get("country") or {}).get("iso"),
        "team": (x.get("team") or {}).get("name") or x.get("team_name"),
        "constructor": (x.get("constructor") or {}).get("name"),
    }


def grid_from(quali: list[tuple[dict, dict]]) -> dict[str, int]:
    """Grid positions from qualifying: Q2 then Q1 (2013+), else best lap over all QP sessions."""
    q = {(s["type"], s.get("number")): c.get("classification") or [] for s, c in quali}
    if ("Q", 2) in q:
        grid, order = {}, []
        for x in sorted((x for x in q[("Q", 2)] if x.get("position")), key=lambda x: x["position"]):
            order.append(rider_row(x)["id"])
        for x in sorted((x for x in q.get(("Q", 1), []) if x.get("position")), key=lambda x: x["position"]):
            rid = rider_row(x)["id"]
            if rid not in order:
                order.append(rid)
        for i, rid in enumerate(order, 1):
            grid[rid] = i
        return grid
    best: dict[str, float] = {}
    for rows in q.values():
        for x in rows:
            t = lap_seconds((x.get("best_lap") or {}).get("time"))
            rid = rider_row(x)["id"]
            if t and (rid not in best or t < best[rid]):
                best[rid] = t
    return {rid: i for i, (rid, _) in enumerate(sorted(best.items(), key=lambda kv: kv[1]), 1)}


def build_event(ev: dict, cat_id: str, year: int, rnd: int, fresh: bool) -> list[dict]:
    sess = api.sessions(ev["id"], cat_id, fresh=fresh)
    races = [s for s in sess if s["type"] in ("RAC", "SPR")]
    quali = [s for s in sess if s["type"] in ("Q", "QP")]
    with ThreadPoolExecutor(2) as pool:
        q_cls = list(pool.map(lambda s: api.classification(s["id"], fresh=fresh), quali))
        r_cls = list(pool.map(lambda s: api.classification(s["id"], fresh=fresh), races))
    grid = grid_from(list(zip(quali, q_cls)))
    pole_id = next((rid for rid, g in grid.items() if g == 1), None)

    # A red-flagged race has a session per part; the last one with a result is the official one.
    final: dict[str, tuple[dict, dict]] = {}
    for s, c in sorted(zip(races, r_cls), key=lambda sc: sc[0].get("number") or 1):
        if c.get("classification") or s["type"] not in final:
            final[s["type"]] = (s, c)

    out = []
    for s, c in final.values():
        records = c.get("records") or []
        pole = next((r for r in records if r.get("type") == "poleLap"), None)
        if pole and (pole.get("rider") or {}).get("riders_id"):
            pole_id = pole["rider"]["riders_id"]  # the official pole, penalties included
        rows = []
        for x in c.get("classification") or []:
            row = rider_row(x)
            row.update(position=x.get("position"), points=x.get("points") or 0, time=x.get("time"),
                       gap=(x.get("gap") or {}).get("first"), laps=x.get("total_laps"),
                       status=x.get("status"), grid=grid.get(row["id"]))
            rows.append(row)
        patch = PATCHES.get((year, ev.get("short_name"), s["type"]))
        if not rows and patch:
            rows = [{**patch, "grid": grid.get(patch["id"])}]
        if not rows:
            continue
        fl = next((r for r in records if r.get("type") == "fastestLap"), None)
        circuit = ev.get("circuit") or {}
        out.append({
            "year": year, "round": rnd, "session": s["type"],
            "event": (ev.get("name") or "").title().replace("Of", "of"),
            "short": ev.get("short_name"), "sponsored": ev.get("sponsored_name"),
            "circuit": circuit.get("name"), "place": circuit.get("place"),
            "country": (ev.get("country") or {}).get("iso"),
            "country_name": (ev.get("country") or {}).get("name"),
            "date": (s.get("date") or ev["date_end"])[:10],
            "condition": ((s.get("condition") or {}).get("track") or ""),
            "pole_id": pole_id,
            "fastest_lap": {"id": ((fl or {}).get("rider") or {}).get("riders_id"),
                            "rider": ((fl or {}).get("rider") or {}).get("full_name"),
                            "time": ((fl or {}).get("bestLap") or {}).get("time")} if fl else None,
            "pdf": c.get("file"), "partial": bool(patch and len(rows) == 1),
            "results": rows,
        })
    return out


def build_season(year: int, season_id: str, category: str, fresh: bool) -> tuple[list[dict], dict]:
    cats = {api.clean(c["name"]): c["id"] for c in api.categories(season_id)}
    cat_id = cats[category]
    evs = api.events(season_id, fresh=fresh)
    with ThreadPoolExecutor(WORKERS) as pool:
        per_event = list(pool.map(lambda a: build_event(a[1], cat_id, year, a[0], fresh),
                                  enumerate(evs, 1)))
    races = [r for lst in per_event for r in lst]
    # Rounds of his class only (some events had no race for it, e.g. 125cc at Laguna Seca).
    rounds = {key: i for i, key in enumerate(sorted({(r["date"][:10], r["short"]) for r in races
                                                     if r["session"] == "RAC"}), 1)}
    by_short = {short: i for (_, short), i in rounds.items()}
    for r in races:
        r["round"] = by_short.get(r["short"], r["round"])
    standings = []
    for x in api.world_standings(season_id, cat_id, fresh=fresh):
        row = rider_row(x)
        row.update(position=x.get("position"), points=x.get("points") or 0, wins=x.get("race_wins") or 0,
                   podiums=x.get("podiums") or 0, sprint_wins=x.get("sprint_wins") or 0,
                   sprint_podiums=x.get("sprint_podiums") or 0)
        standings.append(row)
    return races, {"year": year, "category": category, "standings": standings}


def picture_urls(career: list[dict], up_to: int) -> dict[str, list[str]]:
    """Profile cut-outs and bike shots of a rider, newest first. Seasons up to `up_to` come first:
    later pre-season shoots are often casual clothes rather than leathers."""
    out: dict[str, list[str]] = {"profile": [], "bike": []}
    for step in sorted(career, key=lambda c: (c["season"] <= up_to, c["season"]), reverse=True):
        pics = step.get("pictures") or {}
        for kind in out:
            url = (pics.get(kind) or {}).get("main")
            if url:
                out[kind].append(url)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fresh", action="store_true", help="re-download the newest season")
    args = ap.parse_args()

    print("Rider profile and statistics…")
    prof = api.rider(RIDER_UUID)
    stats = api.rider_stats(RIDER_LEGACY)
    season_ids = api.seasons()
    steps = sorted(prof["career"], key=lambda c: c["season"])

    career, seen_years, spare, latest_photo = [], set(), [], None
    for st in steps:
        pics = st.get("pictures") or {}
        if not st.get("in_grid") and st.get("type") == "Substitute":
            spare.append((st["season"], api.clean(st.get("sponsored_team")), (pics.get("profile") or {}).get("main")))
            latest_photo = (pics.get("profile") or {}).get("main")
            continue  # a listed reserve season, not a raced one
        team = st.get("team") or {}
        career.append({
            "season": st["season"], "number": st.get("number"),
            "category": api.clean((st.get("category") or {}).get("name")),
            "team": api.clean(st.get("sponsored_team")) or team.get("name"),
            "photo": (pics.get("profile") or {}).get("main"),
            "bike": (pics.get("bike") or {}).get("main"),
            "helmet": (pics.get("helmet") or {}).get("main"),
        })
        seen_years.add(st["season"])

    # Drop photos that no longer load; borrow the nearest live one from the same team.
    ok = api.alive([c[k] for c in career for k in ("photo", "bike", "helmet") if c[k]] + [u for *_, u in spare if u])
    for c in career:
        for k in ("photo", "bike", "helmet"):
            if c[k] not in ok:
                c[k] = None
    for c in career:
        if not c["photo"]:
            # Same team, nearest season, earlier first (race leathers over off-season shoots).
            pool = [(abs(o["season"] - c["season"]), o["season"] > c["season"], o["photo"]) for o in career
                    if o["team"] == c["team"] and o["photo"]]
            if pool:
                c["photo_borrowed"] = min(pool)[2]
    for c in career:
        c["photo_exact"] = c["photo"] is not None
        c["photo"] = c["photo"] or c.pop("photo_borrowed", None)
        c.pop("photo_borrowed", None)
    if latest_photo not in ok:
        latest_photo = None

    newest = max(seen_years)
    races, seasons = [], []
    for c in career:
        y = c["season"]
        if y not in season_ids:
            continue
        print(f"  {y} {c['category']}…", flush=True)
        r, s = build_season(y, season_ids[y], c["category"], fresh=args.fresh and y == newest)
        races += r
        seasons.append(s)

    # Rivals worth a photo: anyone who shared a podium with him or finished top 5 in his seasons.
    counts = Counter()
    for r in races:
        for x in r["results"]:
            if x["position"] and x["position"] <= 3 and x["id"] != RIDER_UUID:
                counts[x["id"]] += 1
    for s in seasons:
        for x in s["standings"][:5]:
            counts[x["id"]] += 1
    rivals = [rid for rid, _ in counts.most_common(60)]
    print(f"Photos for {len(rivals)} rivals…")

    def rival(rid: str) -> tuple[str, dict]:
        try:
            p = api.rider(rid)
        except api.MotoGPDataError:
            return rid, {}
        return rid, {"name": f"{p.get('name')} {p.get('surname')}".strip(),
                     "country": (p.get("country") or {}).get("iso"),
                     "birth_date": p.get("birth_date"), "urls": picture_urls(p.get("career") or [], newest)}

    with ThreadPoolExecutor(WORKERS) as pool:
        riders = dict(pool.map(rival, rivals))
    ok = api.alive([u for r in riders.values() for lst in r.get("urls", {}).values() for u in lst])
    for r in riders.values():
        urls = r.pop("urls", {})
        for kind, lst in urls.items():
            r[kind] = next((u for u in lst if u in ok), None)

    print("Cropping portraits…")
    with ThreadPoolExecutor(WORKERS) as pool:
        for c, k in zip(career, pool.map(lambda c: portraits.make(c["photo"]) if c["photo"] else None, career)):
            c["pkey"] = k
        for r, k in zip(riders.values(), pool.map(lambda r: portraits.make(r["profile"]) if r.get("profile") else None,
                                                   riders.values())):
            r["pkey"] = k
    latest_key = portraits.make(latest_photo) if latest_photo else None

    def count(key: str) -> dict:
        v = stats.get(key) or {}
        cats = v.get("categories") if isinstance(v, dict) else v
        return {api.clean(c["category"]["name"]): c.get("count", 0) for c in cats or []}

    def firsts(key: str) -> list[dict]:
        return [{"category": api.clean(x["category"]["name"]), "season": int(x["event"]["season"]),
                 "event": (x["event"]["name"] or "").title().replace("Of", "of"),
                 "circuit": (x["event"].get("circuit") or {}).get("name")} for x in stats.get(key) or []]

    data = {
        "built": dt.datetime.now().isoformat(timespec="minutes"),
        "rider": {
            "id": RIDER_UUID, "name": f"{prof['name']} {prof['surname']}", "birth_date": prof.get("birth_date"),
            "latest_photo": latest_photo, "latest_pkey": latest_key,
            "birth_city": prof.get("birth_city"), "country": (prof.get("country") or {}).get("iso"),
            "height": (prof.get("physical_attributes") or {}).get("height"),
            "weight": (prof.get("physical_attributes") or {}).get("weight"),
            "social": prof.get("social_media") or {}, "career": career,
        },
        "stats": {
            "starts": count("all_races"), "wins": count("grand_prix_victories"), "podiums": count("podiums"),
            "seconds": count("second_positions"), "thirds": count("third_positions"), "poles": count("poles"),
            "fastest_laps": count("race_fastest_laps"), "titles": count("world_championship_wins"),
            "sprint_wins": count("sprint_victories"), "sprint_seconds": count("sprint_second_positions"),
            "sprint_thirds": count("sprint_third_positions"),
            "first_gp": firsts("first_grand_prix"), "first_podium": firsts("first_podiums"),
            "first_win": firsts("first_grand_prix_victories"), "first_pole": firsts("first_pole_positions"),
            "last_win": firsts("last_wins"),
        },
        "seasons": seasons,
        "races": races,
        "riders": riders,
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {OUT} ({OUT.stat().st_size / 1e6:.1f} MB): {len(seasons)} seasons, {len(races)} races/sprints.")


if __name__ == "__main__":
    sys.exit(main())
