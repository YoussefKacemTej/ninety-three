"""Consistent rider pictures from the official cut-out photos.

The official photos mix full-body shots, waist-up shots and bike shots, so the same
card shows a tiny figure for one rider and a big face for the next. This downloads
each photo once and saves two crops found from the transparent outline:

    static/thumbs/<key>.png   square head-and-shoulders (tables, avatars)
    static/bust/<key>.png     3:4 upper body (cards)
"""

from __future__ import annotations

import hashlib
import io
from pathlib import Path

import requests
from PIL import Image

ROOT = Path(__file__).with_name("static")
THUMBS, BUSTS = ROOT / "thumbs", ROOT / "bust"
RAW = Path(__file__).with_name(".cache") / "photos"
_session = requests.Session()
_session.headers["User-Agent"] = "motogp-career-dashboard/0.1"


def key(url: str) -> str:
    return hashlib.sha1(url.encode()).hexdigest()[:16]


def _download(url: str) -> Image.Image | None:
    RAW.mkdir(parents=True, exist_ok=True)
    f = RAW / (key(url) + Path(url).suffix.lower()[:5])
    if not f.exists():
        try:
            r = _session.get(url, timeout=60)
            r.raise_for_status()
        except requests.RequestException:
            return None
        f.write_bytes(r.content)
    try:
        return Image.open(io.BytesIO(f.read_bytes())).convert("RGBA")
    except OSError:
        return None


def _crop(im: Image.Image, box: tuple[float, float, float, float], size: tuple[int, int]) -> Image.Image:
    """Crop with transparent padding where the box leaves the picture."""
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    canvas = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    canvas.paste(im.crop((max(x0, 0), max(y0, 0), min(x1, im.width), min(y1, im.height))),
                 (max(-x0, 0), max(-y0, 0)))
    return canvas.resize(size, Image.LANCZOS)


def make(url: str) -> str | None:
    """Create both crops for a photo URL; returns the key, or None if it can't be used."""
    k = key(url)
    if (THUMBS / f"{k}.png").exists() and (BUSTS / f"{k}.png").exists():
        return k
    im = _download(url)
    if im is None:
        return None
    alpha = im.getchannel("A")
    mask = alpha.point(lambda a: 255 if a > 60 else 0)
    bbox = mask.getbbox()
    if not bbox or bbox == (0, 0, im.width, im.height):  # no cut-out: use the top centre
        bbox = (0, 0, im.width, im.height)
    x0, y0, x1, y1 = bbox
    bw, bh = x1 - x0, y1 - y0

    # Head centre: the alpha mass in the top 10 % of the figure.
    band = mask.crop((x0, y0, x1, y0 + max(4, int(bh * 0.10))))
    cols = [sum(band.crop((i, 0, i + 1, band.height)).getdata()) for i in range(0, band.width, 4)]
    total = sum(cols) or 1
    cx = x0 + sum(i * 4 * c for i, c in enumerate(cols)) / total

    full_body = bh / max(bw, 1) > 1.9
    side = min(bw, bh * (0.27 if full_body else 0.52))
    top = y0 - side * 0.12
    thumb = _crop(im, (cx - side / 2, top, cx + side / 2, top + side), (220, 220))

    bust_h = bh * (0.52 if full_body else 0.95)
    bust_w = bust_h * 0.78
    btop = y0 - bust_h * 0.05
    bust = _crop(im, (cx - bust_w / 2, btop, cx + bust_w / 2, btop + bust_h), (468, 600))

    THUMBS.mkdir(parents=True, exist_ok=True)
    BUSTS.mkdir(parents=True, exist_ok=True)
    thumb.save(THUMBS / f"{k}.png", optimize=True)
    bust.save(BUSTS / f"{k}.png", optimize=True)
    return k


def missing(urls: list[str]) -> list[str]:
    return [u for u in urls if u and not ((THUMBS / f"{key(u)}.png").exists() and (BUSTS / f"{key(u)}.png").exists())]


def ensure(urls: list[str], workers: int = 6) -> int:
    """Create any crops that aren't on disk yet (e.g. on a fresh deploy). Returns how many were made."""
    todo = missing(urls)
    if todo:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(workers) as pool:
            list(pool.map(make, todo))
    return len(todo)


def thumb_url(k: str | None) -> str | None:
    return f"app/static/thumbs/{k}.png" if k else None


def bust_url(k: str | None) -> str | None:
    return f"app/static/bust/{k}.png" if k else None
