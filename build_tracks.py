"""Track outlines for the circuits the F1 dataset doesn't cover, from OpenStreetMap.

Race circuits are mapped in OpenStreetMap as `highway=raceway` lines. For each circuit this
downloads those lines around the track centre, joins them into a graph, leaves out pit lanes
and karting/motocross tracks, and keeps the closed loop whose length is closest to the
official MotoGP lap. The pit lane is used to find the start/finish straight.

Writes data/tracks.geojson (same shape as the F1 dataset). Map data © OpenStreetMap
contributors, ODbL. Run once:  python build_tracks.py
"""

from __future__ import annotations

import itertools
import json
import math
import time
from pathlib import Path

import networkx as nx
import requests

import circuits

OUT = Path(__file__).with_name("data") / "tracks.geojson"
OVERPASS = "https://overpass-api.de/api/interpreter"
UA = {"User-Agent": "motogp-career-dashboard/0.1"}

# Official MotoGP lap length in km: picks the right loop where a site has several layouts.
LAP_KM = {
    "Autódromo Internacional de Goiânia - Ayrton Senna": 3.835, "Balaton Park Circuit": 4.075,
    "Buddh International Circuit": 4.960, "Chang International Circuit": 4.554,
    "Circuit Ricardo Tormo": 4.005, "Circuito de Jerez - Ángel Nieto": 4.423, "CREDITAS Autodrom Brno": 5.403,
    "Donington Park": 4.023, "Le Mans": 4.185, "Mazda Raceway": 3.610,
    "Misano World Circuit Marco Simoncelli": 4.226, "Mobility Resort Motegi": 4.801, "MotorLand Aragón": 5.077,
    "Pertamina Mandalika Circuit": 4.310, "Phillip Island": 4.448, "Sachsenring": 3.671,
    "Termas de Río Hondo": 4.806, "TT Circuit Assen": 4.542,
}
SKIP = ("pit", "kart", "motocross", "drag", "oval", "test", "skid", "drift", "service")


def km(a, b) -> float:
    (lat1, lon1), (lat2, lon2) = a, b
    x = math.radians(lon2 - lon1) * math.cos(math.radians((lat1 + lat2) / 2))
    return math.hypot(x, math.radians(lat2 - lat1)) * 6371.0


def overpass(lat: float, lon: float, radius: int = 2500) -> list[dict]:
    q = f"[out:json][timeout:90];way[highway=raceway](around:{radius},{lat},{lon});out tags geom;"
    for attempt in range(8):
        try:
            r = requests.post(OVERPASS, data={"data": q}, headers=UA, timeout=120)
            if r.status_code == 200:
                return r.json()["elements"]
        except requests.RequestException:
            pass
        time.sleep(min(60, 5 * 2 ** attempt))
    raise RuntimeError("Overpass unavailable")


def is_pit(tags: dict) -> bool:
    return any("pit" in f"{k} {v}".lower() for k, v in tags.items())


def skip(tags: dict) -> bool:
    text = " ".join(f"{k} {v}" for k, v in tags.items()).lower()
    return any(s in text for s in SKIP)


def coord(n):
    """Graph node -> (lat, lon); chain midpoints are ('m', (lat, lon), n)."""
    return n[1] if isinstance(n[0], str) else n


def best_loop(ways: list[dict], target: float) -> list[tuple[float, float]] | None:
    g = nx.Graph()
    for w in ways:
        if skip(w.get("tags", {})):
            continue
        pts = [(p["lat"], p["lon"]) for p in w["geometry"]]
        for a, b in zip(pts, pts[1:]):
            if a != b:
                g.add_edge(a, b, w=km(a, b))
    if g.number_of_nodes() == 0:
        return None
    best, best_err = None, 0.08 * target
    # a track mapped as one closed line has no junctions: it is its own loop
    for comp in nx.connected_components(g):
        sub = g.subgraph(comp)
        if len(comp) > 10 and all(d == 2 for _, d in sub.degree()):
            loop = [n[0] for n in nx.find_cycle(sub)]
            loop.append(loop[0])
            length = sum(km(a, b) for a, b in zip(loop, loop[1:]))
            if abs(length - target) < best_err:
                best, best_err = loop, abs(length - target)
    # contract chains of degree-2 nodes so cycle search runs on junctions only
    junctions = {n for n in g if g.degree(n) != 2}
    h = nx.Graph()
    seen = set()
    for j in junctions or [next(iter(g))]:
        for nb in g[j]:
            if (j, nb) in seen:
                continue
            path, prev, cur = [j], j, nb
            while True:
                path.append(cur)
                seen.add((prev, cur)); seen.add((cur, prev))
                if cur in junctions or cur == j:
                    break
                nxt = [x for x in g[cur] if x != prev]
                if not nxt:
                    break
                prev, cur = cur, nxt[0]
            length = sum(km(a, b) for a, b in zip(path, path[1:]))
            mid = ("m", path[len(path) // 2], len(path))  # midpoint node keeps parallel chains apart
            h.add_edge(path[0], mid, w=length / 2, pts=path[: len(path) // 2 + 1])
            h.add_edge(mid, path[-1], w=length / 2, pts=path[len(path) // 2:])
    deadline = time.time() + 40
    print(f"    graph: {g.number_of_nodes()} nodes, {h.number_of_nodes()} after contraction", flush=True)
    for i, cyc in enumerate(nx.simple_cycles(h, length_bound=80)):
        if i % 2000 == 0 and time.time() > deadline:
            break
        if len(cyc) < 3:
            continue
        edges = list(zip(cyc, cyc[1:] + cyc[:1]))
        length = sum(h[a][b]["w"] for a, b in edges)
        err = abs(length - target)
        if err < best_err:
            pts = []
            for a, b in edges:
                seg = h[a][b]["pts"]
                if seg[0] != coord(a):
                    seg = seg[::-1]
                pts.extend(seg if not pts else seg[1:])
            best, best_err = pts, err
    return best


def orient(loop: list, pits: list[dict]) -> list:
    """Start the loop next to the middle of the pit lane (the start/finish straight)."""
    pit_pts = [(p["lat"], p["lon"]) for w in pits for p in w["geometry"]]
    if not pit_pts:
        return loop
    mid = pit_pts[len(pit_pts) // 2]
    i = min(range(len(loop)), key=lambda k: km(loop[k], mid))
    return loop[i:] + loop[1:i + 1]


def main() -> None:
    feats = {f["properties"]["Name"]: f for f in json.loads(OUT.read_text(encoding="utf-8"))["features"]} \
        if OUT.exists() else {}
    for name, target in LAP_KM.items():
        if name in feats:
            continue
        lat, lon = circuits.coords(name)
        print(f"  fetching {name}", flush=True)
        try:
            ways = overpass(lat, lon)
            if not ways:
                ways = overpass(lat, lon, radius=6000)
        except RuntimeError:
            print(f"  server busy, skipped  {name}", flush=True)
            continue
        loop = best_loop(ways, target)
        if not loop:
            print(f"  no loop  {name}  ({len(ways)} ways)", flush=True)
            continue
        loop = orient(loop, [w for w in ways if is_pit(w.get("tags", {}))])
        length = sum(km(a, b) for a, b in zip(loop, loop[1:]))
        print(f"  {length:5.2f} km (official {target})  {name}", flush=True)
        feats[name] = {"type": "Feature", "properties": {"Name": name, "length": round(length * 1000),
                                                          "source": "OpenStreetMap"},
                       "geometry": {"type": "LineString", "coordinates": [[round(lo, 6), round(la, 6)] for la, lo in loop]}}
        OUT.write_text(json.dumps({"type": "FeatureCollection", "features": list(feats.values())}), encoding="utf-8")
        time.sleep(3)
    print(len(feats), "outlines in", OUT)


if __name__ == "__main__":
    main()
