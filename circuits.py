"""Circuit locations and, where open geometry exists, outlines drawn as SVG.

Outlines come from the open f1-circuits dataset (https://github.com/bacinger/f1-circuits,
MIT licence, (c) Tomislav Bacinger). It covers the tracks MotoGP shares with F1
(Mugello, Sepang, Losail, COTA, Silverstone, Catalunya, Red Bull Ring, Portimão, Estoril,
Indianapolis, Shanghai); every other track is shown with its country flag instead.
"""

from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

import requests

SOURCE = "https://raw.githubusercontent.com/bacinger/f1-circuits/master/f1-circuits.geojson"
CACHE = Path(__file__).with_name(".cache") / "f1-circuits.geojson"
MAX_MATCH_KM = 4.0

# Track centre points, keyed by the circuit name the MotoGP API uses.
COORDS = {
    "Autodromo Internazionale del Mugello": (43.9975, 11.3719),
    "Autódromo Internacional de Goiânia - Ayrton Senna": (-16.7197, -49.1914),
    "Autódromo Internacional do Algarve": (37.2270, -8.6267),
    "Balaton Park Circuit": (47.0067, 18.1998),
    "Buddh International Circuit": (28.3487, 77.5331),
    "CREDITAS Autodrom Brno": (49.2036, 16.4444),
    "Chang International Circuit": (14.9580, 103.0850),
    "Circuit Of The Americas": (30.1328, -97.6411),
    "Circuit Ricardo Tormo": (39.4850, -0.6300),
    "Circuit de Barcelona-Catalunya": (41.5700, 2.2611),
    "Circuito de Jerez - Ángel Nieto": (36.7083, -6.0342),
    "Donington Park": (52.8306, -1.3750),
    "Estoril Circuit": (38.7506, -9.3942),
    "Indianapolis Motor Speedway": (39.7950, -86.2347),
    "Le Mans": (47.9560, 0.2080),
    "Lusail International Circuit": (25.4900, 51.4542),
    "Mazda Raceway": (36.5844, -121.7533),
    "Misano World Circuit Marco Simoncelli": (43.9614, 12.6833),
    "Mobility Resort Motegi": (36.5328, 140.2275),
    "MotorLand Aragón": (41.0778, -0.2050),
    "Pertamina Mandalika Circuit": (-8.8960, 116.3060),
    "Petronas Sepang International Circuit": (2.7608, 101.7381),
    "Phillip Island": (-38.5017, 145.2311),
    "Red Bull Ring - Spielberg": (47.2197, 14.7647),
    "Sachsenring": (50.7917, 12.6889),
    "Shanghai Circuit": (31.3389, 121.2197),
    "Silverstone Circuit": (52.0786, -1.0169),
    "TT Circuit Assen": (52.9617, 6.5236),
    "Termas de Río Hondo": (-27.5065, -64.9164),
}

# Older names the API uses for the same tracks in earlier seasons.
ALIASES = {
    "Twin Ring Motegi": "Mobility Resort Motegi", "Automotodrom Brno": "CREDITAS Autodrom Brno",
    "Motorland Aragon": "MotorLand Aragón", "Circuito de Jerez": "Circuito de Jerez - Ángel Nieto",
    "Misano World Circuit": "Misano World Circuit Marco Simoncelli", "Sepang International Circuit":
    "Petronas Sepang International Circuit", "Losail International Circuit": "Lusail International Circuit",
}


def coords(name: str | None) -> tuple[float, float] | None:
    name = (name or "").strip()
    return COORDS.get(name) or COORDS.get(ALIASES.get(name, ""))


@lru_cache(maxsize=1)
def _features() -> list[dict]:
    if not CACHE.exists():
        try:
            resp = requests.get(SOURCE, timeout=20)
            resp.raise_for_status()
        except requests.RequestException:
            return []
        CACHE.parent.mkdir(exist_ok=True)
        CACHE.write_bytes(resp.content)
    feats = json.loads(CACHE.read_text(encoding="utf-8"))["features"]
    for f in feats:
        pts = f["geometry"]["coordinates"]
        f["_lat"] = sum(c[1] for c in pts) / len(pts)
        f["_lon"] = sum(c[0] for c in pts) / len(pts)
    return feats


LOCAL = Path(__file__).with_name("data") / "tracks.geojson"  # built by build_tracks.py from OpenStreetMap


@lru_cache(maxsize=1)
def _local() -> dict[str, dict]:
    if not LOCAL.exists():
        return {}
    out = {}
    for f in json.loads(LOCAL.read_text(encoding="utf-8"))["features"]:
        pts = f["geometry"]["coordinates"]
        f["_lat"] = sum(c[1] for c in pts) / len(pts)
        f["_lon"] = sum(c[0] for c in pts) / len(pts)
        out[f["properties"]["Name"]] = f
    return out


@lru_cache(maxsize=64)
def match(name: str | None) -> dict | None:
    """The outline of the named circuit: the F1 dataset, else the OpenStreetMap build."""
    c = coords(name)
    if not c:
        return None
    name = (name or "").strip()
    local = _local().get(name) or _local().get(ALIASES.get(name, ""))
    lat, lon = c
    best, best_km = None, MAX_MATCH_KM
    for f in _features():
        km = math.hypot(f["_lat"] - lat, (f["_lon"] - lon) * math.cos(math.radians(lat))) * 111.0
        if km < best_km:
            best, best_km = f, km
    return best or local


def length_km(feature: dict | None) -> float | None:
    if not feature:
        return None
    m = feature["properties"].get("length")
    return round(m / 1000, 3) if m else None


def svg_path(feature: dict, width: float, height: float, pad: float = 10) -> tuple[str, tuple[float, float]]:
    pts_ll = feature["geometry"]["coordinates"]
    lat0 = math.radians(feature["_lat"])
    pts = [(lon * math.cos(lat0), lat) for lon, lat in pts_ll]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    sc = min((width - 2 * pad) / ((maxx - minx) or 1), (height - 2 * pad) / ((maxy - miny) or 1))
    ox = (width - (maxx - minx) * sc) / 2
    oy = (height - (maxy - miny) * sc) / 2
    xy = [(ox + (x - minx) * sc, height - (oy + (y - miny) * sc)) for x, y in pts]
    d = "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in xy)
    if math.dist(xy[0], xy[-1]) < 3 * pad:
        d += "Z"
    return d, xy[0]


def outline_svg(feature: dict | None, width: int, height: int, stroke: str, *, stroke_width: float = 3.0,
                dot: str = "#FF3B1F", pad: float = 10) -> str:
    if not feature:
        return ""
    d, (sx, sy) = svg_path(feature, width, height, pad)
    return (
        f'<svg viewBox="0 0 {width} {height}" preserveAspectRatio="xMidYMid meet" xmlns="http://www.w3.org/2000/svg">'
        f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{stroke_width * 3.5:.1f}" '
        f'stroke-linejoin="round" stroke-linecap="round" opacity=".18"/>'
        f'<path class="c" d="{d}" pathLength="1" fill="none" stroke="{stroke}" stroke-width="{stroke_width}" '
        f'stroke-linejoin="round" stroke-linecap="round"/>'
        f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{stroke_width * 1.4:.1f}" fill="{dot}" '
        f'stroke="#0F0F14" stroke-width="1.5"/></svg>'
    )


def flag_url(iso: str | None) -> str | None:
    if not iso or len(iso) != 2 or iso in ("EU",):
        return None
    return f"https://photos.motogp.com/countries/flags/iso2/{iso.upper()}.svg"
