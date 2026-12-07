"""Designed graphics, all generated as SVG: the app mark, rider avatars, constructor badges,
plus the colour system (one colour per manufacturer, one per Márquez team).
"""

from __future__ import annotations

import base64
import html
from pathlib import Path

BRAND = "NINETY·THREE"
TAGLINE = "Marc Márquez career archive"
ACCENT = "#FF3B1F"
FONT = "'Titillium Web','Segoe UI',Arial,sans-serif"

# Manufacturer colours, used for every rider in tables and charts.
CONSTRUCTOR_COLORS = {
    "Honda": "#F26522", "Ducati": "#D40000", "Yamaha": "#2F6BFF", "Suzuki": "#1FC8E6", "KTM": "#FF9A00",
    "Aprilia": "#8E5CF6", "Derbi": "#E8336D", "Suter": "#F5C400", "Kalex": "#A7AEBB", "FTR": "#6B7A90",
    "Moriwaki": "#14B87A", "Tech 3": "#9AA9C0", "Speed Up": "#EC4899", "MV Agusta": "#7FB3FF",
    "Gilera": "#C02626", "Loncin": "#E0B040", "Mahindra": "#C83434", "Motobi": "#A3A3A3", "BMW": "#5B8DEF",
    "ART": "#6C7A89", "Moto2": "#A7AEBB", "Inmotec": "#6D8B74", "Pons Kalex": "#A7AEBB",
}
FALLBACK = "#7C7C8C"

# Márquez's own teams: the livery colour of each era.
TEAM_COLORS = {
    "Repsol KTM 125cc": "#FF7A00", "Red Bull KTM Moto Sport": "#FF7A00", "Red Bull Ajo Motorsport": "#E8336D",
    "Team CatalunyaCaixa Repsol": "#F5A300", "Team Catalunya Caixa Repsol": "#F5A300",
    "Repsol Honda Team": "#F26522", "Gresini Racing MotoGP": "#8FB4E8", "Ducati Lenovo Team": "#D40000",
}


def constructor_color(name: str | None) -> str:
    return CONSTRUCTOR_COLORS.get((name or "").strip(), FALLBACK)


def team_color(team: str | None, constructor: str | None = None) -> str:
    return TEAM_COLORS.get((team or "").strip()) or constructor_color(constructor)


def _uri(svg: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def text_on(hex_colour: str) -> str:
    h = hex_colour.lstrip("#")
    if len(h) != 6:
        return "#FFFFFF"
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return "#0F0F14" if 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.62 else "#FFFFFF"


def initials(name: str) -> str:
    parts = [p for p in name.split() if p]
    if not parts:
        return "?"
    return (parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")).upper()


def rider_avatar(name: str, number, colour: str) -> str:
    """Square tile: livery glow, big outlined race number, rider initials."""
    num = html.escape(str(number)) if number not in (None, "", "None") else ""
    ini = html.escape(initials(name))
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">'
        f'<defs><radialGradient id="g" cx="50%" cy="100%" r="95%">'
        f'<stop offset="0" stop-color="{colour}"/><stop offset=".6" stop-color="{colour}" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="#15151C"/></radialGradient></defs>'
        f'<rect width="200" height="200" fill="#15151C"/><rect width="200" height="200" fill="url(#g)"/>'
        f'<text x="196" y="196" text-anchor="end" font-family="{FONT}" font-weight="900" font-style="italic" '
        f'font-size="120" fill="none" stroke="#FFFFFF" stroke-opacity=".22" stroke-width="2.5">{num}</text>'
        f'<text x="100" y="118" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="58" '
        f'letter-spacing="2" fill="#FFFFFF">{ini}</text></svg>'
    )
    return _uri(svg)


def constructor_badge(name: str, colour: str | None = None) -> str:
    colour = colour or constructor_color(name)
    ink = text_on(colour)
    ab = html.escape((name or "?").replace(" ", "")[:3].upper())
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 80">'
        f'<defs><clipPath id="r"><rect width="120" height="80" rx="14"/></clipPath></defs>'
        f'<g clip-path="url(#r)"><rect width="120" height="80" fill="{colour}"/>'
        f'<path d="M78 0h16L66 80H50z" fill="{ink}" fill-opacity=".14"/>'
        f'<path d="M100 0h8L80 80h-8z" fill="{ink}" fill-opacity=".14"/></g>'
        f'<text x="60" y="52" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="30" '
        f'letter-spacing="1.5" fill="{ink}">{ab}</text></svg>'
    )
    return _uri(svg)


def brand_mark(size: int = 34) -> str:
    """The app mark: a slanted 93 with a lean line, like a bike tipped into a corner."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 64 64">'
        f'<rect width="64" height="64" rx="16" fill="{ACCENT}"/>'
        f'<path d="M8 54 L56 22" stroke="#0F0F14" stroke-opacity=".35" stroke-width="5" stroke-linecap="round"/>'
        f'<text x="33" y="43" text-anchor="middle" font-family="{FONT}" font-weight="900" font-style="italic" '
        f'font-size="30" fill="#fff" letter-spacing="-1">93</text></svg>'
    )


def brand_png(path: Path, size: int = 128) -> Path:
    """PNG version of the mark for the browser tab. Drawn with Pillow."""
    if path.exists():
        return path
    from PIL import Image, ImageDraw, ImageFont

    s = size / 64
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=int(16 * s), fill=ACCENT)
    d.line([(8 * s, 54 * s), (56 * s, 22 * s)], fill=(15, 15, 20, 90), width=int(5 * s))
    font = None
    for f in ("arialbi.ttf", "seguibli.ttf", "DejaVuSans-BoldOblique.ttf"):
        try:
            font = ImageFont.truetype(f, int(30 * s))
            break
        except OSError:
            continue
    font = font or ImageFont.load_default()
    d.text((33 * s, 33 * s), "93", fill="white", font=font, anchor="mm")
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)
    return path
