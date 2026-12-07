"""Marc Márquez career dashboard. Run with:  streamlit run app.py"""

from __future__ import annotations

import datetime as dt
import html
import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import career
import circuits
import design
import news
import portraits
import stories

ICON = design.brand_png(Path(__file__).with_name("static") / "brand.png")
st.set_page_config(page_title=f"{design.BRAND} · Marc Márquez", page_icon=str(ICON), layout="wide")

A = design.ACCENT
GOLD = "#F5C542"
CAT_ORDER = ["125cc", "Moto2", "MotoGP"]

# ---------- styling ----------

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Titillium+Web:ital,wght@0,400;0,600;0,700;0,900;1,900&display=swap');
html, body, [class*="css"], .stMarkdown, .stDataFrame, button, input { font-family: 'Titillium Web', sans-serif; }
h1, h2, h3 { font-weight: 900 !important; letter-spacing: -0.01em; }
.block-container { padding-top: 3.6rem; max-width: 1400px; }
.eyebrow { color: #ACC; font-weight: 700; font-size: .8rem; letter-spacing: .14em; text-transform: uppercase; }
.page-title { font-size: 2.6rem; font-weight: 900; line-height: 1.05; margin: .1rem 0 .3rem; }
.page-sub { color: #A0A0B0; margin-bottom: 1.4rem; }
.brand { display: flex; align-items: center; gap: 10px; margin: 0 0 14px; }
.brand b { font-weight: 900; letter-spacing: .14em; font-size: 1.05rem; color: #fff; }
.brand small { display: block; color: #8A8A99; font-size: .68rem; letter-spacing: .14em; text-transform: uppercase; }
@keyframes rise { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }

/* hero */
.hero { position: relative; display: grid; grid-template-columns: 1.25fr 1fr; min-height: 380px; border-radius: 20px;
        overflow: hidden; border: 1px solid #262632; margin-bottom: 18px; animation: rise .6s ease-out both;
        background: radial-gradient(90% 120% at 85% 100%, color-mix(in srgb, #ACC 55%, transparent), transparent 60%),
                    linear-gradient(120deg, #15151C 30%, #1C1218); }
.hero .txt { padding: 30px 34px; z-index: 2; display: flex; flex-direction: column; }
.hero .name { font-size: 3.6rem; font-weight: 900; line-height: .95; margin: 6px 0 8px; text-transform: uppercase; }
.hero .name span { display: block; color: #ACC; }
.hero .facts { color: #B8B8C6; font-size: .95rem; }
.hero .facts b { color: #fff; }
.hero .num { position: absolute; right: -10px; bottom: -70px; font-size: 22rem; font-weight: 900; font-style: italic;
             line-height: 1; color: transparent; -webkit-text-stroke: 2px rgba(255,255,255,.09); z-index: 0; }
.hero .pic { position: relative; z-index: 1; display: flex; align-items: flex-end; justify-content: center; }
.hero .pic img { max-height: 380px; max-width: 100%; object-fit: contain; filter: drop-shadow(0 10px 30px rgba(0,0,0,.6)); }
.titles { display: flex; flex-wrap: wrap; gap: 6px; margin-top: auto; padding-top: 18px; }
.titles .t { border-radius: 10px; padding: 5px 10px 4px; background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.1);
             line-height: 1.05; border-top: 3px solid var(--tc); }
.titles .t b { display: block; font-size: 1.05rem; } .titles .t small { color: #A0A0B0; font-size: .7rem; letter-spacing: .08em; text-transform: uppercase; }

/* KPI tiles */
.kpis { display: grid; grid-template-columns: repeat(7, 1fr); gap: 10px; margin-bottom: 18px; }
.kpi { background: #1A1A23; border: 1px solid #262632; border-radius: 14px; padding: 12px 14px; animation: rise .5s ease-out both; }
.kpi .v { font-size: 2.1rem; font-weight: 900; line-height: 1; }
.kpi .l { color: #A0A0B0; font-size: .74rem; letter-spacing: .12em; text-transform: uppercase; font-weight: 700; margin-top: 4px; }
.kpi .s { color: #7C7C8C; font-size: .76rem; margin-top: 6px; line-height: 1.25; }
@media (max-width: 1100px) { .kpis { grid-template-columns: repeat(4, 1fr); } .hero { grid-template-columns: 1fr; } }

/* rider cards */
.card { background: #1A1A23; border-radius: 14px; overflow: hidden; border: 1px solid #262632; height: 100%; }
.card-body { padding: 14px 16px 16px; }
.accent { height: 4px; }
.dcard .photo { height: 230px; background: #22222D center 32% / cover no-repeat; position: relative; }
.dcard.big .photo { height: 290px; }
.dcard .photo.cut { background: radial-gradient(120% 90% at 50% 100%, var(--tc) 0%, color-mix(in srgb, var(--tc) 35%, #0F0F14) 55%, #15151C 100%);
                    display: flex; justify-content: center; align-items: flex-end; overflow: hidden; }
.dcard .photo.cut img { height: 100%; width: auto; object-fit: contain; filter: drop-shadow(0 6px 14px rgba(0,0,0,.45)); }
.dcard .photo.cut.bike { align-items: center; }
.dcard .photo.cut.bike img { width: 92%; height: auto; max-height: 92%; }
.dcard .photo.designed img { width: 100%; height: 100%; object-fit: cover; display: block; }
.dcard .pos { position: absolute; left: 12px; top: 10px; font-size: 2.2rem; font-weight: 900; color: #fff; text-shadow: 0 2px 10px rgba(0,0,0,.6); z-index: 2; }
.dcard .me { position: absolute; right: 10px; top: 12px; z-index: 2; }
.first { color: #A0A0B0; font-size: .95rem; line-height: 1; }
.last { font-size: 1.45rem; font-weight: 900; text-transform: uppercase; line-height: 1.15; }
.team-row { display: flex; align-items: center; gap: 8px; margin-top: 6px; color: #C8C8D4; font-size: .9rem; }
.team-row img { height: 22px; width: 33px; border-radius: 5px; }
.pts { font-size: 1.9rem; font-weight: 900; margin-top: 8px; }
.pts small { font-size: .8rem; color: #A0A0B0; font-weight: 600; margin-left: 4px; }
.stat-row { display: flex; flex-wrap: wrap; gap: 6px 16px; color: #A0A0B0; font-size: .85rem; }
.stat-row b { color: #F2F2F5; }
.pill { display: inline-block; padding: 3px 10px; border-radius: 99px; font-size: .75rem; font-weight: 700; background: #262632; color: #C8C8D4; }
.pill.mm { background: #ACC; color: #fff; }
.pill.gold { background: #F5C542; color: #15151C; }

/* race hero */
.race-hero { display: grid; grid-template-columns: 1.3fr 1fr; background: #1A1A23; border: 1px solid #262632;
             border-radius: 16px; overflow: hidden; margin-bottom: 18px; animation: rise .6s ease-out both; }
.race-hero .info { padding: 22px 26px; }
.race-hero .rname { font-size: 2rem; font-weight: 900; line-height: 1.1; margin: 4px 0 6px; }
.race-hero .meta { color: #A0A0B0; }
.race-hero .mine { display: flex; align-items: center; gap: 14px; margin-top: 16px; padding-top: 14px; border-top: 1px solid #262632; }
.race-hero .mine .big { font-size: 2.6rem; font-weight: 900; line-height: 1; }
.race-hero .mine small { display: block; color: #8A8A99; font-size: .72rem; letter-spacing: .12em; text-transform: uppercase; }
.track-box { display: flex; align-items: center; justify-content: center; padding: 14px; min-height: 230px;
             background: radial-gradient(circle at 60% 40%, #24242F, #14141B 75%); }
.track-box svg { width: 100%; height: 220px; }
.track-box img.flag { width: 62%; max-height: 180px; object-fit: contain; border-radius: 8px; box-shadow: 0 10px 30px rgba(0,0,0,.5); }
.podium { display: grid; grid-template-columns: 1fr 1.15fr 1fr; gap: 14px; align-items: end; margin-bottom: 18px; }
.podium .dcard .photo { height: 200px; }
.podium .p1 .dcard .photo { height: 250px; }

/* head to head */
.h2h { background: #1A1A23; border: 1px solid #262632; border-radius: 14px; padding: 16px 18px; margin: 14px 0; }
.h2h-row { display: grid; grid-template-columns: 70px 1fr 170px 1fr 70px; align-items: center; gap: 10px; padding: 7px 0; border-bottom: 1px solid #22222C; }
.h2h-row:last-child { border-bottom: none; }
.h2h-row .v { font-weight: 800; font-size: 1.05rem; } .h2h-row .v.l { text-align: right; }
.h2h-row .v.win { color: #fff; } .h2h-row .v.lose { color: #6A6A7A; }
.h2h-row .lab { text-align: center; color: #A0A0B0; font-size: .78rem; letter-spacing: .1em; text-transform: uppercase; }
.h2h-bar { height: 8px; background: #262632; border-radius: 99px; overflow: hidden; display: flex; }
.h2h-bar.l { justify-content: flex-end; }
.h2h-bar div { height: 100%; border-radius: 99px; }
.h2h-head { display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; margin-bottom: 6px; }
.h2h-head .n { font-weight: 900; font-size: 1.2rem; } .h2h-head .n.r { text-align: right; }
.h2h-head .vs { color: #ACC; font-weight: 900; letter-spacing: .15em; padding: 0 16px; }

/* calendar */
.cal { background: #1A1A23; border: 1px solid #262632; border-radius: 14px; overflow: hidden; height: 100%;
       animation: rise .5s ease-out both; transition: transform .2s ease, border-color .2s ease; }
.cal:hover { transform: translateY(-4px); border-color: var(--tc); }
.cal-top { position: relative; height: 130px; background: radial-gradient(circle at 65% 40%, color-mix(in srgb, var(--tc) 22%, transparent), transparent 70%), #14141B; }
.cal-top svg { position: absolute; inset: 12px 12px 10px 58px; width: calc(100% - 70px); height: calc(100% - 22px); }
.cal-top svg .c { stroke-dasharray: 1; stroke-dashoffset: 0; }
.cal:hover .cal-top svg .c { animation: drawc 1.4s ease-in-out; }
@keyframes drawc { from { stroke-dashoffset: 1; } to { stroke-dashoffset: 0; } }
.cal-top img.flag { position: absolute; right: 16px; top: 50%; transform: translateY(-50%); height: 62px; border-radius: 6px; opacity: .9; box-shadow: 0 6px 16px rgba(0,0,0,.5); }
.cal-num { position: absolute; left: 12px; top: 6px; font-size: 3rem; font-weight: 900; line-height: 1; color: transparent; -webkit-text-stroke: 1.2px rgba(255,255,255,.28); }
.cal-flagline { position: absolute; left: 0; right: 0; bottom: 0; height: 3px; background: var(--tc); }
.cal-body { padding: 10px 14px 14px; }
.cal-date { color: #ACC; font-weight: 700; font-size: .76rem; letter-spacing: .12em; text-transform: uppercase; }
.cal .cname { font-weight: 800; font-size: 1.05rem; line-height: 1.15; margin: 2px 0; }
.cal .cmeta { color: #A0A0B0; font-size: .82rem; line-height: 1.3; }
.cal-foot { display: flex; align-items: center; gap: 10px; margin-top: 10px; padding-top: 10px; border-top: 1px solid #262632; min-height: 46px; }
.cal-foot .res { font-size: 1.7rem; font-weight: 900; line-height: 1; min-width: 54px; }
.cal-foot .who { line-height: 1.15; font-size: .85rem; color: #C8C8D4; }
.cal-foot .who small { display: block; color: #8A8A99; font-size: .68rem; letter-spacing: .1em; text-transform: uppercase; }

/* eras + milestones */
.era { background: #1A1A23; border: 1px solid #262632; border-radius: 16px; overflow: hidden; height: 100%; animation: rise .5s ease-out both; }
.era .bikebox { height: 170px; display: flex; align-items: center; justify-content: center;
                background: radial-gradient(110% 90% at 50% 100%, color-mix(in srgb, var(--tc) 55%, transparent), #14141B 75%); position: relative; }
.era .bikebox img { max-width: 92%; max-height: 150px; object-fit: contain; filter: drop-shadow(0 8px 18px rgba(0,0,0,.5)); }
.era .bikebox .yrs { position: absolute; left: 14px; top: 10px; font-weight: 900; font-size: 1.05rem; text-shadow: 0 2px 8px rgba(0,0,0,.6); }
.era .bikebox .big93 { font-size: 5.5rem; font-weight: 900; font-style: italic; color: transparent; -webkit-text-stroke: 2px rgba(255,255,255,.35); }
.era .body { padding: 12px 16px 16px; }
.era .tm { font-weight: 900; font-size: 1.15rem; line-height: 1.15; }
.era .sub { color: #A0A0B0; font-size: .85rem; margin-bottom: 8px; }
.ms { display: grid; grid-template-columns: 110px 1fr; gap: 14px; padding: 12px 0; border-bottom: 1px solid #22222C; }
.ms:last-child { border-bottom: none; }
.ms .k { color: #ACC; font-weight: 800; font-size: .78rem; letter-spacing: .1em; text-transform: uppercase; padding-top: 3px; }
.ms .d b { font-size: 1.05rem; } .ms .d small { display: block; color: #8A8A99; }
.rec { background: #1A1A23; border: 1px solid #262632; border-radius: 14px; padding: 14px 16px; height: 100%; }
.rec .v { font-size: 2rem; font-weight: 900; line-height: 1; } .rec .v small { font-size: .9rem; color: #A0A0B0; }
.rec .l { font-weight: 700; margin-top: 4px; } .rec .s { color: #8A8A99; font-size: .82rem; margin-top: 2px; }

/* portraits */
.dcard .photo.cut img { height: 100%; width: auto; }
.av { display: inline-flex; flex: none; border-radius: 50%; overflow: hidden;
      background: radial-gradient(circle at 50% 100%, var(--tc), #15151C 85%); }
.av img { width: 100%; height: 100%; object-fit: cover; }
.era .plate { position: relative; width: 100%; height: 100%; display: flex; align-items: center; justify-content: center;
              background: repeating-linear-gradient(115deg, transparent 0 22px, color-mix(in srgb, var(--tc) 18%, transparent) 22px 30px); }
.era .plate .cons { position: absolute; right: 14px; bottom: 10px; font-weight: 900; letter-spacing: .3em; font-size: .78rem; color: rgba(255,255,255,.7); }
.era .tag { position: absolute; right: 12px; bottom: 8px; font-size: .68rem; letter-spacing: .14em; text-transform: uppercase; color: rgba(255,255,255,.55); font-weight: 700; }

/* section header used on the new pages */
.head { display: flex; align-items: flex-end; justify-content: space-between; gap: 20px; margin-bottom: 1.2rem; }

/* incidents timeline */
.tl { position: relative; margin: 6px 0 10px 8px; padding-left: 26px; border-left: 2px solid #262632; }
.tl .it { position: relative; background: #1A1A23; border: 1px solid #262632; border-radius: 14px; padding: 14px 18px; margin-bottom: 12px;
          animation: rise .5s ease-out both; }
.tl .it::before { content: ""; position: absolute; left: -35px; top: 18px; width: 14px; height: 14px; border-radius: 50%;
                  background: var(--kc); box-shadow: 0 0 0 4px #0F0F14, 0 0 18px var(--kc); }
.tl .top { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.tl .yr { font-weight: 900; font-size: 1.25rem; }
.tl .kind { font-size: .68rem; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; padding: 2px 9px; border-radius: 99px;
            color: #0F0F14; background: var(--kc); }
.tl .ev { color: #8A8A99; font-size: .85rem; }
.tl h4 { margin: 6px 0 4px; font-weight: 900; font-size: 1.12rem; }
.tl p { color: #B8B8C6; margin: 0; line-height: 1.45; }
.tl .data { margin-top: 10px; display: inline-flex; gap: 14px; background: #14141B; border: 1px solid #23232E; border-radius: 10px;
            padding: 6px 12px; font-size: .82rem; color: #A0A0B0; }
.tl .data b { color: #fff; }

/* facts */
.fact { position: relative; overflow: hidden; background: #1A1A23; border: 1px solid #262632; border-radius: 16px; padding: 18px 20px 20px;
        height: 100%; animation: rise .5s ease-out both; }
.fact .n { position: absolute; right: 10px; top: -18px; font-size: 6rem; font-weight: 900; font-style: italic; color: transparent;
           -webkit-text-stroke: 1.5px rgba(255,255,255,.07); }
.fact .big { font-size: 2.3rem; font-weight: 900; line-height: 1; color: #ACC; }
.fact h4 { margin: 6px 0 6px; font-weight: 900; font-size: 1.1rem; }
.fact p { color: #B8B8C6; margin: 0; line-height: 1.45; font-size: .95rem; }

/* news */
.news { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.ncard { display: block; text-decoration: none !important; background: #1A1A23; border: 1px solid #262632; border-radius: 14px;
         padding: 14px 16px; transition: border-color .2s, transform .2s; animation: rise .4s ease-out both; }
.ncard:hover { border-color: #ACC; transform: translateY(-2px); }
.ncard .src { display: flex; align-items: center; gap: 8px; color: #8A8A99; font-size: .75rem; letter-spacing: .08em; text-transform: uppercase; font-weight: 700; }
.ncard .src i { width: 22px; height: 22px; border-radius: 6px; background: #ACC; color: #fff; font-style: normal; display: inline-flex;
                align-items: center; justify-content: center; font-size: .72rem; }
.ncard .t { color: #F2F2F5; font-weight: 700; font-size: 1.02rem; line-height: 1.3; margin-top: 8px; }
.ncard.lead { grid-column: 1 / -1; padding: 22px 24px; background: radial-gradient(circle at 90% 0%, color-mix(in srgb, #ACC 25%, transparent), transparent 55%), #1A1A23; }
.ncard.lead .t { font-size: 1.5rem; font-weight: 900; }
@media (max-width: 900px) { .news { grid-template-columns: 1fr; } }
</style>
""".replace("#ACC", A)
st.markdown(CSS, unsafe_allow_html=True)


# ---------- small helpers ----------

def esc(x) -> str:
    return html.escape(str(x if x is not None else ""))


def split_name(full: str) -> tuple[str, str]:
    parts = (full or "").split(" ")
    return " ".join(parts[:-1]), parts[-1]


def ordinal(n) -> str:
    if n is None or pd.isna(n):
        return "–"
    n = int(n)
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def result_label(r: dict) -> str:
    if r.get("result") in ("Finished",) and pd.notna(r.get("position")):
        return f"P{int(r['position'])}"
    return {"Absent": "—"}.get(r.get("result"), r.get("result") or "—")


def result_color(r: dict) -> str:
    p = r.get("position")
    if pd.notna(p) and r.get("result") == "Finished":
        return GOLD if p == 1 else ("#E0E0E8" if p <= 3 else "#C8C8D4")
    return "#6A6A7A"


def style_fig(fig, height=420):
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font_family="Titillium Web", height=height, margin=dict(l=10, r=10, t=30, b=10))
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#24242E", zeroline=False)
    return fig


def is_me(rid) -> bool:
    return rid == career.me()


def rider_photo(rid: str, name: str, number, colour: str, year: int | None = None, kind: str = "bust") -> str:
    """A cropped official portrait (bust for cards, thumb for tables), else a designed tile."""
    pkey = career.photo_for(year)["pkey"] if is_me(rid) else career.rider_info(rid).get("pkey")
    if pkey:
        return portraits.bust_url(pkey) if kind == "bust" else portraits.thumb_url(pkey)
    return design.rider_avatar(name, number or (93 if is_me(rid) else None), colour)


def photo_html(url: str, colour: str) -> str:
    if url.startswith("data:"):
        return f'<div class="photo designed"><img src="{url}" alt="">'
    return f'<div class="photo cut" style="--tc:{colour}"><img src="{esc(url)}" alt="">'


def rider_card(rid, name, team, constructor, number, *, year=None, pos=None, points=None, extra="", big=False) -> str:
    colour = design.team_color(team, constructor) if is_me(rid) else design.constructor_color(constructor)
    first, last = split_name(name)
    badge = design.constructor_badge(constructor or "?", design.constructor_color(constructor))
    pos_html = f'<div class="pos">{esc(pos)}</div>' if pos is not None else ""
    me_html = '<div class="me"><span class="pill mm">#93</span></div>' if is_me(rid) else ""
    pts_html = f'<div class="pts">{points:g}<small>PTS</small></div>' if points is not None else ""
    return (
        f'<div class="card dcard {"big" if big else ""}"><div class="accent" style="background:{colour}"></div>'
        f'{photo_html(rider_photo(rid, name, number, colour, year), colour)}{pos_html}{me_html}</div>'
        f'<div class="card-body"><div class="first">{esc(first)}</div><div class="last">{esc(last)}</div>'
        f'<div class="team-row"><img src="{badge}"><span>{esc(team)}</span></div>{pts_html}{extra}</div></div>'
    )


def photo_column(df: pd.DataFrame, year: int | None) -> list[str]:
    return [rider_photo(r["id"], r["rider"], r.get("number"), design.constructor_color(r.get("constructor")), year,
                        kind="thumb") for r in df.to_dict("records")]


def avatar(rid: str, name: str, number, colour: str, year: int | None = None, size: int = 34) -> str:
    url = rider_photo(rid, name, number, colour, year, kind="thumb")
    return (f'<span class="av" style="width:{size}px;height:{size}px;--tc:{colour}">'
            f'<img src="{url if url.startswith("data:") else esc(url)}" alt=""></span>')


def highlight_me(df: pd.DataFrame, ids: pd.Series):
    """Styler that tints his row."""
    mask = ids.eq(career.me()).tolist()
    nums = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    fmt = {c: (lambda v: "–" if pd.isna(v) else f"{v:+g}") if c == "gained" else
           (lambda v: "–" if pd.isna(v) else f"{v:g}") for c in nums}
    return (df.style.format(fmt)
            .apply(lambda row: [f"background-color: {A}33; font-weight: 700" if mask[row.name] else ""
                                for _ in row], axis=1))


# ---------- career page ----------

def render_career() -> None:
    raw = career.raw()
    rider, stats = raw["rider"], raw["stats"]
    seasons = career.seasons()
    first_year, last_year = int(seasons["year"].min()), int(seasons["year"].max())
    born = dt.date.fromisoformat(rider["birth_date"])
    latest = career.photo_for(last_year)
    pic = rider.get("latest_photo") or latest["photo"] or latest["nearest_photo"]

    champs = seasons[seasons["champion"]]
    chips = "".join(f'<div class="t" style="--tc:{design.team_color(r.team)}"><b>{r.year}</b><small>{esc(r.category)}</small></div>'
                    for r in champs.itertuples())
    first, last = split_name(rider["name"].replace("Marquez", "Márquez"))
    pic_html = f'<img src="{esc(pic)}" alt="">' if pic else ""
    st.markdown(
        f'<div class="hero"><div class="num">93</div><div class="txt">'
        f'<div class="eyebrow">Grand Prix career · {first_year}–{last_year}</div>'
        f'<div class="name">{esc(first)}<span>{esc(last)}</span></div>'
        f'<div class="facts">Born <b>{born.strftime("%d %B %Y")}</b> in <b>{esc(rider["birth_city"])}</b>, Spain'
        f' · <b>{rider["height"]}</b> cm · <b>{rider["weight"]}</b> kg<br>'
        f'125cc → Moto2 → MotoGP · KTM, Derbi, Suter, Honda, Ducati · always <b>#93</b></div>'
        f'<div class="titles">{chips}</div></div>'
        f'<div class="pic">{pic_html}</div></div>',
        unsafe_allow_html=True)

    def tile(label, d, extra_note=""):
        total = sum(d.values())
        parts = " · ".join(f"{d[c]} {c}" for c in reversed(CAT_ORDER) if d.get(c))
        return (f'<div class="kpi"><div class="v">{total}</div><div class="l">{label}</div>'
                f'<div class="s">{parts}{extra_note}</div></div>')

    sprint = {"MotoGP": sum(stats["sprint_wins"].values())}
    tiles = [tile("World titles", stats["titles"]), tile("GP wins", stats["wins"]), tile("GP podiums", stats["podiums"]),
             tile("Pole positions", stats["poles"]), tile("Fastest laps", stats["fastest_laps"]),
             tile("GP starts", stats["starts"]),
             tile("Sprint wins", sprint, f' · {sum(stats["sprint_wins"].values()) + sum(stats["sprint_seconds"].values()) + sum(stats["sprint_thirds"].values())} sprint podiums')]
    st.markdown(f'<div class="kpis">{"".join(tiles)}</div>', unsafe_allow_html=True)

    t_over, t_seasons, t_records, t_eras = st.tabs(["Overview", "Season by season", "Records & milestones", "Eras"])
    with t_over:
        render_overview(seasons)
    with t_seasons:
        render_season_table(seasons)
    with t_records:
        render_records(rider, stats)
    with t_eras:
        render_eras(seasons)
    st.caption("Totals in the tiles are the official MotoGP career statistics. Charts are counted race by race from "
               "the official classifications, so a pole or fastest lap can differ by one where the record was "
               "adjusted after the session.")


def category_bands(fig, seasons: pd.DataFrame) -> None:
    for cat in CAT_ORDER:
        yrs = seasons[seasons["category"] == cat]["year"]
        if yrs.empty:
            continue
        fig.add_vrect(x0=yrs.min() - .5, x1=yrs.max() + .5, fillcolor="#FFFFFF", opacity=.03 if cat != "Moto2" else .06,
                      line_width=0, annotation_text=cat, annotation_position="top left",
                      annotation_font=dict(color="#8A8A99", size=12))


def render_overview(seasons: pd.DataFrame) -> None:
    g = career.gp()
    left, right = st.columns([1.4, 1], gap="large")
    with left:
        st.subheader("Every Grand Prix, season by season")
        g = g.assign(kind=pd.cut(g["position"], [0, 1, 3, 10, 15, 99], labels=["Win", "Podium", "Top 10", "Points", "No points"]))
        g["kind"] = g["kind"].astype(str)
        g.loc[g["result"].isin(["DNF", "DSQ", "Excluded"]), "kind"] = "DNF"
        g.loc[g["result"].isin(["Absent", "DNS"]), "kind"] = "Missed"
        order = ["Win", "Podium", "Top 10", "Points", "No points", "DNF", "Missed"]
        colors = {"Win": A, "Podium": "#FF9C84", "Top 10": "#6E6E86", "Points": "#4A4A5C", "No points": "#363645",
                  "DNF": "#2A2A33", "Missed": "rgba(255,255,255,.04)"}
        cnt = g.groupby(["year", "kind"]).size().reset_index(name="races")
        fig = px.bar(cnt, x="year", y="races", color="kind", category_orders={"kind": order}, color_discrete_map=colors)
        fig.update_traces(marker_line_width=0)
        fig.for_each_trace(lambda t: t.update(marker_line_color="#4A4A5C", marker_line_width=1) if t.name == "Missed" else None)
        category_bands(fig, seasons)
        fig.update_layout(legend_title=None, legend=dict(orientation="h", y=1.1, x=0), xaxis_title=None,
                          yaxis_title="Grands Prix", bargap=.18, xaxis=dict(dtick=1, tickangle=-45))
        st.plotly_chart(style_fig(fig, 430), width="stretch")
    with right:
        st.subheader("Championship finish")
        s = seasons.dropna(subset=["position"])
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=s["year"], y=s["position"], mode="lines+markers", line=dict(color="#6E6E86", width=2),
                                 marker=dict(size=9, color=[GOLD if p == 1 else "#C8C8D4" for p in s["position"]]),
                                 customdata=s[["category", "team", "points"]],
                                 hovertemplate="%{x} · P%{y}<br>%{customdata[0]} · %{customdata[1]}<br>%{customdata[2]:g} pts<extra></extra>"))
        fig.add_trace(go.Scatter(x=s[s["position"] == 1]["year"], y=[1] * int((s["position"] == 1).sum()), mode="text",
                                 text=["★"] * int((s["position"] == 1).sum()), textposition="top center",
                                 textfont=dict(color=GOLD, size=16), hoverinfo="skip"))
        category_bands(fig, seasons)
        for a in fig.layout.annotations:  # band labels are already on the chart to the left
            a.text = ""
        fig.update_yaxes(autorange="reversed", title="Final position", type="log", tickvals=[1, 2, 3, 5, 8, 13],
                         ticktext=["1", "2", "3", "5", "8", "13"])
        fig.update_layout(showlegend=False, xaxis=dict(dtick=2))
        st.plotly_chart(style_fig(fig, 430), width="stretch")
        missed = seasons[seasons["position"].isna()]["year"].tolist()
        if missed:
            st.caption(f"No classification in {', '.join(map(str, missed))}: he raced once before the arm injury.")

    a, b = st.columns(2, gap="large")
    with a:
        st.subheader("Where he finished")
        started = career.gp()
        started = started[started["started"]]
        bins = started["position"].apply(lambda p: f"P{int(p)}" if pd.notna(p) and p <= 10 else ("P11+" if pd.notna(p) else "DNF"))
        order = [f"P{i}" for i in range(1, 11)] + ["P11+", "DNF"]
        cnt = bins.value_counts().reindex(order, fill_value=0).reset_index()
        cnt.columns = ["finish", "races"]
        fig = px.bar(cnt, x="finish", y="races", text="races")
        fig.update_traces(marker_color=[A if f == "P1" else ("#FF9C84" if f in ("P2", "P3") else "#4A4A5C") for f in cnt["finish"]],
                          textposition="outside", cliponaxis=False)
        fig.update_layout(xaxis_title=None, yaxis_title="Grands Prix started")
        st.plotly_chart(style_fig(fig, 340), width="stretch")
    with b:
        st.subheader("Points per season")
        fig = px.bar(seasons, x="year", y="points", color="category", category_orders={"category": CAT_ORDER},
                     color_discrete_map={"125cc": "#FF9A00", "Moto2": "#F5C400", "MotoGP": A},
                     hover_data=["team", "position"], text="points")
        fig.update_traces(texttemplate="%{text:.0f}", textposition="outside", cliponaxis=False, marker_line_width=0)
        fig.update_layout(legend_title=None, legend=dict(orientation="h", y=1.12, x=0), xaxis=dict(dtick=2),
                          xaxis_title=None, yaxis_title="Championship points")
        st.plotly_chart(style_fig(fig, 340), width="stretch")
        st.caption("Points scales differ: sprints (from 2023) add points on top of the Grand Prix.")


def render_season_table(seasons: pd.DataFrame) -> None:
    df = seasons.copy()
    df["badge"] = [design.constructor_badge(c or "?", design.team_color(t, c)) for c, t in zip(df["constructor"], df["team"])]
    df["title"] = df["champion"].map(lambda c: "🏆" if c else "")
    df["position"] = df["position"].map(lambda p: ordinal(p) if pd.notna(p) else "–")
    cols = ["year", "category", "badge", "team", "constructor", "position", "title", "points", "starts", "wins",
            "podiums", "poles", "fastest_laps", "sprint_wins", "dnf", "absent", "avg_finish"]
    st.dataframe(
        df[cols].sort_values("year", ascending=False), hide_index=True, width="stretch", row_height=38,
        height=38 * len(df) + 40,
        column_config={
            "year": st.column_config.NumberColumn("Season", format="%d", width="small"),
            "category": "Class", "badge": st.column_config.ImageColumn("", width="small"),
            "team": st.column_config.TextColumn("Team", width="medium"), "constructor": "Bike",
            "position": st.column_config.TextColumn("Champ.", width="small"),
            "title": st.column_config.TextColumn("", width="small"),
            "points": st.column_config.ProgressColumn("Points", format="%d", min_value=0,
                                                      max_value=float(df["points"].max())),
            "starts": st.column_config.NumberColumn("Starts", width="small"),
            "wins": st.column_config.NumberColumn("Wins", width="small"),
            "podiums": st.column_config.NumberColumn("Podiums", width="small"),
            "poles": st.column_config.NumberColumn("Poles", width="small"),
            "fastest_laps": st.column_config.NumberColumn("Fast laps", width="small"),
            "sprint_wins": st.column_config.NumberColumn("Sprint wins", width="small"),
            "dnf": st.column_config.NumberColumn("DNF", width="small"),
            "absent": st.column_config.NumberColumn("Missed", width="small", help="Grands Prix missed (injury)"),
            "avg_finish": st.column_config.NumberColumn("Avg finish", format="%.1f", width="small"),
        })


def render_records(rider: dict, stats: dict) -> None:
    g = career.gp()
    born = pd.Timestamp(rider["birth_date"])
    started = g[g["started"]]
    wins = started[started["win"]]

    def age(ts) -> str:
        days = (pd.Timestamp(ts) - born).days
        years = int(days // 365.2425)
        return f"{years} years, {int(days - years * 365.2425)} days"

    win_streak = career.streaks("win")
    pod_streak = career.streaks("podium")
    started = started.assign(scored=started["points"] > 0)
    pts_streak = career.streaks("scored", started)
    by_circuit = wins.groupby("circuit").size().sort_values(ascending=False)
    top_circ = by_circuit.index[0] if len(by_circuit) else ""
    lowest = wins.loc[wins["grid"].idxmax()] if wins["grid"].notna().any() else None
    seasons = career.seasons()
    best_season = seasons.loc[seasons["wins"].idxmax()]
    best_pts = seasons.loc[seasons["points"].idxmax()]
    pole_wins = int((wins["pole"]).sum())

    recs = [
        (f"{win_streak[0]}", "wins in a row", f"{win_streak[1]} → {win_streak[2]}"),
        (f"{pod_streak[0]}", "podiums in a row", f"{pod_streak[1]} → {pod_streak[2]}"),
        (f"{int(by_circuit.iloc[0]) if len(by_circuit) else 0}", f"wins at {top_circ}", "his most successful track"),
        (f"{int(best_season['wins'])}", f"Grand Prix wins in {int(best_season['year'])}",
         f"out of {int(best_season['races'])} races"),
        (f"{best_pts['points']:g}", f"points in {int(best_pts['year'])}", "his biggest season total"),
        (f"{pole_wins}", "wins from pole", f"of {len(wins)} wins counted race by race"),
        (f"P{int(lowest['grid'])}" if lowest is not None else "–", "furthest back he started and won",
         f"{lowest['event']} {int(lowest['year'])}" if lowest is not None else ""),
        (f"{pts_streak[0]}", "points finishes in a row", f"{pts_streak[1]} → {pts_streak[2]}"),
    ]
    for start in range(0, len(recs), 4):
        cols = st.columns(4)
        for col, (v, l, s) in zip(cols, recs[start:start + 4]):
            col.markdown(f'<div class="rec"><div class="v">{esc(v)}</div><div class="l">{esc(l)}</div>'
                         f'<div class="s">{esc(s)}</div></div>', unsafe_allow_html=True)
        st.write("")

    left, right = st.columns([1.1, 1], gap="large")
    with left:
        st.subheader("Milestones")
        dates = {}
        for r in g.to_dict("records"):
            dates.setdefault((r["year"], r["event"].lower()), r["date"])

        def when(m):
            d = dates.get((m["season"], career.nice_event(m["event"]).lower()))
            return f" · aged {age(d)}" if d is not None else ""

        rows = []
        for key, label in (("first_gp", "First race"), ("first_podium", "First podium"), ("first_pole", "First pole"),
                           ("first_win", "First win"), ("last_win", "Last win")):
            for m in sorted(stats.get(key) or [], key=lambda m: m["season"]):
                rows.append((m["season"], f'<div class="ms"><div class="k">{label}<br>{esc(m["category"])}</div>'
                                          f'<div class="d"><b>{esc(career.nice_event(m["event"]))} {m["season"]}</b>'
                                          f'<small>{esc(m["circuit"])}{esc(when(m))}</small></div></div>'))
        seasons_won = career.seasons()
        for r in seasons_won[seasons_won["champion"]].itertuples():
            last_race = g[g["year"] == r.year]["date"].max()
            rows.append((r.year + .5, f'<div class="ms"><div class="k">World champion<br>{esc(r.category)}</div>'
                                      f'<div class="d"><b>{r.year} · {esc(r.team)}</b><small>{r.wins} wins, '
                                      f'{r.points:g} points · aged {age(last_race)} at the final round</small></div></div>'))
        rows.sort(key=lambda x: x[0])
        st.markdown(f'<div class="h2h">{"".join(h for _, h in rows)}</div>', unsafe_allow_html=True)
    with right:
        st.subheader("Most wins by circuit")
        top = by_circuit.head(12).reset_index()
        top.columns = ["circuit", "wins"]
        fig = px.bar(top.iloc[::-1], x="wins", y="circuit", orientation="h", text="wins")
        fig.update_traces(marker_color=A, textposition="outside", cliponaxis=False)
        fig.update_layout(yaxis_title=None, xaxis_title="Grand Prix wins (all classes)")
        st.plotly_chart(style_fig(fig, 470), width="stretch")


def render_eras(seasons: pd.DataFrame) -> None:
    eras = []
    for team, grp in seasons.groupby((seasons["team"].str.replace(" ", "") != seasons["team"].shift().str.replace(" ", "")).cumsum()):
        eras.append(grp)
    cols_per_row = 3
    for start in range(0, len(eras), cols_per_row):
        cols = st.columns(cols_per_row)
        for col, grp in zip(cols, eras[start:start + cols_per_row]):
            y0, y1 = int(grp["year"].min()), int(grp["year"].max())
            team = grp["team"].iloc[-1]
            colour = design.team_color(team, grp["constructor"].iloc[-1])
            bike = next((career.photo_for(y)["bike"] for y in range(y1, y0 - 1, -1) if career.photo_for(y)["bike"]), None)
            cons = grp["constructor"].iloc[-1] or ""
            # A real bike photo where one exists, otherwise a livery plate: never the rider.
            art = (f'<img src="{esc(bike)}" alt="{esc(cons)} bike"><div class="tag">Race bike</div>' if bike else
                   f'<div class="plate"><div class="big93">93</div><div class="cons">{esc(cons.upper())}</div></div>')
            titles = int(grp["champion"].sum())
            yrs = f"{y0}" if y0 == y1 else f"{y0}–{y1}"
            extra = (f'<div class="stat-row"><span><b>{int(grp["starts"].sum())}</b> starts</span>'
                     f'<span><b>{int(grp["wins"].sum())}</b> wins</span><span><b>{int(grp["podiums"].sum())}</b> podium{"s" if int(grp["podiums"].sum()) != 1 else ""}</span>'
                     f'<span><b>{int(grp["poles"].sum())}</b> poles</span>'
                     f'<span><b>{titles}</b> title{"s" if titles != 1 else ""}</span></div>')
            col.markdown(f'<div class="era" style="--tc:{colour}"><div class="bikebox"><div class="yrs">{yrs}</div>{art}</div>'
                         f'<div class="body"><div class="tm">{esc(team)}</div>'
                         f'<div class="sub">{esc(grp["category"].iloc[0])} · {esc(grp["constructor"].iloc[-1])}</div>'
                         f'{extra}</div></div>', unsafe_allow_html=True)
        st.write("")


# ---------- season page ----------

def render_season(year: int) -> None:
    st_all = career.standings()
    table = st_all[st_all["year"] == year].sort_values("position").reset_index(drop=True)
    seasons = career.seasons().set_index("year")
    s = seasons.loc[year]
    races = career.races()
    yr = races[races["year"] == year]

    mine_txt = (f"Márquez: <b>{ordinal(s['position'])}</b> · {s['points']:g} pts · {s['wins']} wins · {s['podiums']} podiums"
                if pd.notna(s["position"]) else f"Márquez started {s['starts']} of {s['races']} Grands Prix")
    st.markdown(
        f'<div class="eyebrow">{esc(s["category"])} World Championship · {year}</div>'
        f'<div class="page-title">{"Champion season" if s["champion"] else "The " + str(year) + " season"}</div>'
        f'<div class="page-sub">{esc(s["team"])} · {esc(s["constructor"])} · {mine_txt}</div>',
        unsafe_allow_html=True)

    top = table.head(3).to_dict("records")
    order = [1, 0, 2] if len(top) == 3 else list(range(len(top)))
    cols = st.columns([1, 1.25, 1][: len(order)])
    for col, i in zip(cols, order):
        d = top[i]
        gap = "" if i == 0 else f"−{top[0]['points'] - d['points']:g} to P1"
        extra = f'<div class="stat-row"><span><b>{d["wins"]}</b> wins</span><span><b>{d["podiums"]}</b> podiums</span><span>{gap}</span></div>'
        col.markdown(rider_card(d["id"], d["rider"], d["team"], d["constructor"], d["number"], year=year,
                                pos=f"P{d['position']}", points=d["points"], extra=extra, big=(i == 0)),
                     unsafe_allow_html=True)
    st.write("")

    t_st, t_race, t_prog, t_h2h, t_cal = st.tabs(["Standings", "Race explorer", "Points progression", "Head to head", "Calendar"])
    with t_st:
        df = table.copy()
        df["photo"] = photo_column(df, year)
        df["badge"] = [design.constructor_badge(c or "?") for c in df["constructor"]]
        show = df[["position", "photo", "rider", "number", "badge", "team", "points", "wins", "podiums"]
                  + (["sprint_wins"] if df["sprint_wins"].sum() else [])]
        st.dataframe(
            highlight_me(show, df["id"]), hide_index=True, width="stretch", row_height=38,
            height=38 * min(len(df), 24) + 40,
            column_config={
                "position": st.column_config.NumberColumn("Pos", width="small"),
                "photo": st.column_config.ImageColumn("", width="small"),
                "rider": st.column_config.TextColumn("Rider", width="medium"),
                "number": st.column_config.NumberColumn("#", width="small"),
                "badge": st.column_config.ImageColumn("", width="small"),
                "team": "Team",
                "points": st.column_config.ProgressColumn("Points", format="%d", min_value=0,
                                                          max_value=float(df["points"].max() or 1)),
                "wins": st.column_config.NumberColumn("Wins", width="small"),
                "podiums": st.column_config.NumberColumn("Podiums", width="small"),
                "sprint_wins": st.column_config.NumberColumn("Sprint wins", width="small"),
            })
        st.caption("Rival photos are each rider's latest official picture.")
    with t_race:
        render_race_explorer(year, yr)
    with t_prog:
        render_progression(year, table)
    with t_h2h:
        render_season_h2h(year, table)
    with t_cal:
        render_calendar(year, yr)


def race_hero(r: dict, eyebrow: str) -> str:
    feat = circuits.match(r["circuit"])
    flag = circuits.flag_url(r["country"])
    art = circuits.outline_svg(feat, 420, 240, "#F2F2F5", stroke_width=4, dot=A) if feat else (
        f'<img class="flag" src="{flag}">' if flag else "")
    length = circuits.length_km(feat)
    lab = result_label(r)
    note = {"Absent": "Did not take part", "DNS": "Did not start", "DNF": "Did not finish"}.get(r["result"], "")
    if r["result"] == "Finished":
        bits = [f"from grid {int(r['grid'])}" if pd.notna(r.get("grid")) else "",
                "pole position" if r["pole"] else "", "fastest lap" if r["fastest_lap"] else "",
                f"+{r['points']:g} pts" if r.get("points") else ""]
        note = " · ".join(b for b in bits if b)
    sess = "Sprint" if r["session"] == "SPR" else "Grand Prix"
    cond = f'<span class="pill">{esc(r["condition"])}</span>' if r.get("condition") else ""
    partial = ('<div class="meta" style="margin-top:8px">The full classification of this race is missing from the '
               f'results service: only his result is shown. <a href="{esc(r["pdf"])}" target="_blank">Official PDF</a></div>'
               if r.get("partial") else "")
    return (
        f'<div class="race-hero"><div class="info"><div class="eyebrow">{esc(eyebrow)}</div>'
        f'<div class="rname">{esc(r["event"])}</div>'
        f'<div class="meta">{esc(r["circuit"])}<br>{esc(r["place"])}, {esc(r["country_name"])}'
        f'{f" · {length:.3f} km" if length else ""}</div>'
        f'<div style="margin-top:10px"><span class="pill">{sess}</span> '
        f'{cond}</div>'
        f'<div class="mine"><div class="big" style="color:{result_color(r)}">{esc(lab)}</div>'
        f'<div><small>Márquez</small>{esc(note)}</div></div>{partial}</div>'
        f'<div class="track-box">{art}</div></div>'
    )


def render_race_explorer(year: int, yr: pd.DataFrame) -> None:
    has_sprint = (yr["session"] == "SPR").any()
    c1, c2 = st.columns([3, 1])
    gps = yr[yr["session"] == "RAC"].sort_values("round")
    labels = {f"Round {r.round} · {r.event}": r.round for r in gps.itertuples()}
    pick = c1.selectbox("Race", list(labels), index=len(labels) - 1, label_visibility="collapsed", key=f"race{year}")
    rnd = labels[pick]
    session = "RAC"
    if has_sprint and (yr[(yr["round"] == rnd) & (yr["session"] == "SPR")]).shape[0]:
        session = "SPR" if c2.segmented_control("Session", ["Grand Prix", "Sprint"], default="Grand Prix",
                                                 label_visibility="collapsed", key=f"sess{year}") == "Sprint" else "RAC"
    r = yr[(yr["round"] == rnd) & (yr["session"] == session)].iloc[0].to_dict()
    eyebrow = f'Round {rnd} · {r["date"].strftime("%d %b %Y")}'
    st.markdown(race_hero(r, eyebrow), unsafe_allow_html=True)

    res = career.results()
    df = res[(res["year"] == year) & (res["round"] == rnd) & (res["session"] == session)].copy()
    df = df.sort_values(["position", "laps"], ascending=[True, False], na_position="last").reset_index(drop=True)

    podium = df[df["position"] <= 3].sort_values("position").to_dict("records")
    if len(podium) == 3:
        html_cards = []
        for i, cls in ((1, "p2"), (0, "p1"), (2, "p3")):
            p = podium[i]
            extra = (f'<div class="stat-row"><span>Grid <b>{int(p["grid"]) if pd.notna(p["grid"]) else "–"}</b></span>'
                     f'<span>{esc(p["time"] if i == 0 else ("+" + str(p["gap"]) if p.get("gap") else ""))}</span></div>')
            html_cards.append(f'<div class="{cls}">' + rider_card(p["id"], p["rider"], p["team"], p["constructor"],
                                                                 p["number"], year=year, pos=f"P{i + 1}", extra=extra) + "</div>")
        st.markdown(f'<div class="podium">{"".join(html_cards)}</div>', unsafe_allow_html=True)

    df["gained"] = df["grid"] - df["position"]
    df["photo"] = photo_column(df, year)
    df["gap"] = df.apply(lambda x: x["time"] if x["position"] == 1 else (f"+{x['gap']}" if x["gap"] and x["gap"] != "0.000" else ""), axis=1)
    df["finish"] = df.apply(lambda x: f"P{int(x['position'])}" if pd.notna(x["position"]) else x["result"], axis=1)
    left, right = st.columns([1.5, 1], gap="large")
    with left:
        st.subheader("Classification")
        show = df[["finish", "photo", "rider", "number", "team", "constructor", "grid", "gained", "gap", "points"]]
        st.dataframe(
            highlight_me(show, df["id"]), hide_index=True, width="stretch", row_height=38,
            height=38 * min(len(df), 22) + 40,
            column_config={
                "finish": st.column_config.TextColumn("Pos", width="small"),
                "photo": st.column_config.ImageColumn("", width="small"),
                "rider": "Rider", "number": st.column_config.NumberColumn("#", width="small"),
                "team": "Team", "constructor": "Bike",
                "grid": st.column_config.NumberColumn("Grid", width="small"),
                "gained": st.column_config.NumberColumn("+/−", format="%+d", width="small"),
                "gap": "Time / gap", "points": st.column_config.NumberColumn("Pts", format="%g", width="small"),
            })
    with right:
        st.subheader("Places gained / lost")
        gdf = df.dropna(subset=["gained"]).sort_values("gained")
        if gdf.empty:
            st.info("No grid data for this race.")
        else:
            colours = [A if is_me(i) else design.constructor_color(c) for i, c in zip(gdf["id"], gdf["constructor"])]
            fig = go.Figure(go.Bar(x=gdf["gained"], y=gdf["rider"], orientation="h", marker_color=colours,
                                   hovertemplate="%{y}: %{x:+d}<extra></extra>"))
            fig.update_layout(yaxis_title=None, xaxis_title="Grid − finish", showlegend=False)
            st.plotly_chart(style_fig(fig, 38 * min(len(df), 22) + 40), width="stretch")
    st.caption("Grid worked out from qualifying (Q2 then Q1 from 2013, best lap before); grid penalties are not included.")


def render_progression(year: int, table: pd.DataFrame) -> None:
    res = career.results()
    yr = res[res["year"] == year]
    pts = (yr.groupby(["round", "id"], as_index=False)["points"].sum()
           .pivot(index="round", columns="id", values="points").fillna(0).cumsum())
    n = st.slider("Riders shown", 3, min(15, len(table)), min(6, len(table)), key=f"n{year}")
    ids = table.head(n)["id"].tolist()
    if career.me() not in ids and career.me() in pts:
        ids.append(career.me())
    ids = [i for i in ids if i in pts]
    names = dict(zip(table["id"], table["rider"]))
    cons = dict(zip(table["id"], table["constructor"]))
    fig = go.Figure()
    seen = set()
    ends = []
    for rid in ids:
        c = A if is_me(rid) else design.constructor_color(cons.get(rid))
        dash = "solid" if (is_me(rid) or cons.get(rid) not in seen) else "dash"
        if not is_me(rid):
            seen.add(cons.get(rid))
        name = names.get(rid, rid)
        fig.add_trace(go.Scatter(x=pts.index, y=pts[rid], name=name, mode="lines+markers",
                                 line=dict(color=c, width=4 if is_me(rid) else 2, dash=dash),
                                 marker=dict(size=6 if is_me(rid) else 4),
                                 hovertemplate=f"{esc(name)}: %{{y:g}}<extra></extra>"))
        ends.append((pts[rid].iloc[-1], name, c))
    ends.sort(reverse=True)
    min_gap = (ends[0][0] or 1) * 0.035
    placed = []
    last_round = pts.index.max()
    for val, name, c in ends:
        y = val if not placed or placed[-1] - val >= min_gap else placed[-1] - min_gap
        placed.append(y)
        fig.add_annotation(x=last_round, y=y, xanchor="left", xshift=10, showarrow=False,
                           text=f"<b>{esc(split_name(name)[1])}</b> {val:g}", font=dict(color=c, size=13))
    fig.update_layout(xaxis_title="Round", yaxis_title="Cumulative points", showlegend=False, hovermode="x unified")
    fig = style_fig(fig, 540)
    fig.update_layout(margin=dict(l=10, r=110, t=30, b=10))
    st.plotly_chart(fig, width="stretch")
    st.caption("Summed from race (and sprint) results; penalties after the fact can make this differ slightly from "
               "the official table.")


def h2h_block(name_a: str, name_b: str, col_a: str, col_b: str, sa: dict, sb: dict, lower_better: set) -> str:
    rows_html = []
    for k in sa:
        va, vb = sa[k], sb[k]
        if va is None or vb is None or pd.isna(va) or pd.isna(vb):
            continue
        if k in lower_better:
            wa, wb = (1 / va if va else 0), (1 / vb if vb else 0)
            a_wins = va < vb
        else:
            wa, wb, a_wins = va, vb, va > vb
        tot = (wa + wb) or 1
        fmt = (lambda v: f"{v:.1f}") if isinstance(va, float) and not float(va).is_integer() or k.startswith("Avg") else (lambda v: f"{v:g}")
        tie = va == vb
        rows_html.append(
            f'<div class="h2h-row"><div class="v l {"win" if a_wins or tie else "lose"}">{fmt(va)}</div>'
            f'<div class="h2h-bar l"><div style="width:{100 * wa / tot:.0f}%;background:{col_a}"></div></div>'
            f'<div class="lab">{esc(k)}</div>'
            f'<div class="h2h-bar"><div style="width:{100 * wb / tot:.0f}%;background:{col_b}"></div></div>'
            f'<div class="v {"win" if not a_wins or tie else "lose"}">{fmt(vb)}</div></div>')
    return (f'<div class="h2h"><div class="h2h-head"><div class="n" style="color:{col_a}">{esc(name_a)}</div>'
            f'<div class="vs">VS</div><div class="n r" style="color:{col_b}">{esc(name_b)}</div></div>'
            f'{"".join(rows_html)}</div>')


def duel_stats(m: pd.DataFrame, suffix: str) -> dict:
    pos = m["position" + suffix]
    ahead = m["mm_ahead"] if suffix == "" else (~m["mm_ahead"] & ~m["both_out"])
    return {"Finished ahead": int(ahead.sum()), "Wins": int((pos == 1).sum()), "Podiums": int((pos <= 3).sum()),
            "Poles": int((m["pole_id"] == m["id" + suffix]).sum()), "Points": float(m["points" + suffix].sum()),
            "DNFs": int(pos.isna().sum()), "Avg finish": float(pos.mean()) if pos.notna().any() else None}


def render_season_h2h(year: int, table: pd.DataFrame) -> None:
    others = table[table["id"] != career.me()]
    if others.empty or career.me() not in set(table["id"]):
        st.info("He was not classified this season.")
        return
    names = others["rider"].tolist()
    # First in the list is his closest rival: P2 if he won the title, else the champion.
    pick = st.selectbox("Rival", names, index=0, key=f"h2h{year}")
    rival = others[others["rider"] == pick].iloc[0]
    res = career.results()
    yr = res[(res["year"] == year) & (res["session"] == "RAC")]
    m = career.head_to_head(rival["id"], yr)
    me_row = table[table["id"] == career.me()].iloc[0]
    a, b = st.columns(2)
    for col, d in ((a, me_row), (b, rival)):
        extra = (f'<div class="stat-row" style="margin-top:6px"><span>Champ. <b>{ordinal(d["position"])}</b></span>'
                 f'<span><b>{d["wins"]}</b> wins</span><span><b>{d["podiums"]}</b> podiums</span></div>')
        col.markdown(rider_card(d["id"], d["rider"], d["team"], d["constructor"], d["number"], year=year,
                                points=d["points"], extra=extra), unsafe_allow_html=True)
    if m.empty:
        st.info("No Grand Prix that both of them started.")
        return
    ca, cb = A, design.constructor_color(rival["constructor"])
    if cb == ca or rival["constructor"] == "Ducati" and me_row["constructor"] == "Ducati":
        cb = "#FFFFFF"
    st.markdown(h2h_block("Márquez", pick, ca, cb, duel_stats(m, ""), duel_stats(m, "_r"), {"Avg finish", "DNFs"}),
                unsafe_allow_html=True)
    long = pd.concat([m[["round", "event", "position"]].assign(rider="Márquez"),
                      m[["round", "event", "position_r"]].rename(columns={"position_r": "position"}).assign(rider=pick)])
    fig = px.line(long, x="round", y="position", color="rider", markers=True, hover_data=["event"],
                  color_discrete_map={"Márquez": ca, pick: cb})
    fig.update_yaxes(autorange="reversed", title="Finishing position")
    fig.update_layout(xaxis_title="Round", legend_title=None, hovermode="x unified", legend=dict(orientation="h", y=1.08, x=0))
    st.plotly_chart(style_fig(fig, 380), width="stretch")
    st.caption(f"Grands Prix both started in {year}: {len(m)}. Gaps in a line are non-finishes.")


def render_calendar(year: int, yr: pd.DataFrame) -> None:
    gps = yr[yr["session"] == "RAC"].sort_values("round").to_dict("records")
    spr = {r["round"]: r for r in yr[yr["session"] == "SPR"].to_dict("records")}
    per_row = 4
    for start in range(0, len(gps), per_row):
        cols = st.columns(per_row)
        for offset, (col, r) in enumerate(zip(cols, gps[start:start + per_row])):
            col.markdown(calendar_card(r, spr.get(r["round"]), 0.03 * (start + offset)), unsafe_allow_html=True)
        st.write("")


def calendar_card(r: dict, sprint: dict | None, delay: float) -> str:
    p = r.get("position")
    if r["result"] == "Finished" and p == 1:
        accent = GOLD
    elif r["result"] == "Finished" and p <= 3:
        accent = A
    elif r["result"] in ("Absent", "DNS"):
        accent = "#2E2E3A"
    else:
        accent = "#4A4A5C"
    feat = circuits.match(r["circuit"])
    flag = circuits.flag_url(r["country"])
    art = circuits.outline_svg(feat, 220, 116, "#F2F2F5" if accent != "#2E2E3A" else "#5A5A6A", stroke_width=3,
                               dot=A) if feat else (f'<img class="flag" src="{flag}">' if flag else "")
    spr_txt = ""
    if sprint:
        spr_txt = f'<small>Sprint {esc(result_label(sprint))}</small>'
    if r["result"] in ("Absent", "DNS"):
        foot = f'<div class="res" style="color:#5A5A6A">{esc(result_label(r))}</div><div class="who"><small>Márquez</small>{"Did not start" if r["result"] == "DNS" else "Missed (injury)"}</div>'
    else:
        winner = r.get("winner") or "–"
        av = avatar(r["winner_id"], winner, None, design.constructor_color(r.get("winner_constructor")), r["year"]) \
            if isinstance(r.get("winner_id"), str) else ""
        foot = (f'<div class="res" style="color:{result_color(r)}">{esc(result_label(r))}</div>{av}'
                f'<div class="who"><small>{"Pole · " if r["pole"] else ""}Winner</small>'
                f'{esc("Márquez" if r.get("winner_id") == career.me() else winner)}{spr_txt}</div>')
    return (
        f'<div class="cal" style="--tc:{accent};animation-delay:{delay:.2f}s">'
        f'<div class="cal-top"><span class="cal-num">{int(r["round"]):02d}</span>{art}<div class="cal-flagline"></div></div>'
        f'<div class="cal-body"><div class="cal-date">{r["date"].strftime("%d %b %Y")}</div>'
        f'<div class="cname">{esc(r["event"])}</div><div class="cmeta">{esc(r["circuit"])}</div>'
        f'<div class="cal-foot">{foot}</div></div></div>'
    )


# ---------- circuits page ----------

def render_circuits() -> None:
    st.markdown('<div class="eyebrow">Every track he raced</div><div class="page-title">Circuits</div>'
                '<div class="page-sub">Grands Prix only, all three classes.</div>', unsafe_allow_html=True)
    g = career.gp()
    started = g[g["started"]]
    agg = started.groupby("circuit").agg(
        starts=("year", "size"), wins=("win", "sum"), podiums=("podium", "sum"), poles=("pole", "sum"),
        best=("position", "min"), avg=("position", "mean"), first=("year", "min"), last=("year", "max"),
        country=("country", "last"), place=("place", "last")).reset_index()
    agg["win_rate"] = agg["wins"] / agg["starts"]
    agg["lat"] = agg["circuit"].map(lambda c: (circuits.coords(c) or (None, None))[0])
    agg["lon"] = agg["circuit"].map(lambda c: (circuits.coords(c) or (None, None))[1])
    agg = agg.sort_values(["wins", "podiums"], ascending=False).reset_index(drop=True)

    geo = agg.dropna(subset=["lat"])
    fig = go.Figure(go.Scattergeo(
        lat=geo["lat"], lon=geo["lon"], text=geo["circuit"], mode="markers",
        marker=dict(size=8 + geo["wins"] * 2.2, color=geo["win_rate"], colorscale=[[0, "#3A3A48"], [.4, "#FF9C84"], [1, A]],
                    cmin=0, cmax=max(.6, float(geo["win_rate"].max())), line=dict(color="#0F0F14", width=1), opacity=.92,
                    colorbar=dict(title="Win rate", tickformat=".0%", thickness=10, len=.6)),
        customdata=geo[["starts", "wins", "podiums", "place"]],
        hovertemplate="<b>%{text}</b><br>%{customdata[3]}<br>%{customdata[0]} starts · %{customdata[1]} wins · "
                      "%{customdata[2]} podiums<extra></extra>"))
    fig.update_geos(showcountries=True, countrycolor="#2A2A36", showcoastlines=False, showland=True, landcolor="#1A1A23",
                    showocean=True, oceancolor="#0F0F14", bgcolor="rgba(0,0,0,0)", projection_type="natural earth",
                    showframe=False, lataxis_range=[-50, 70])
    fig.update_layout(height=470, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)",
                      font_family="Titillium Web", template="plotly_dark", dragmode=False)
    st.plotly_chart(fig, width="stretch", config={"scrollZoom": False})
    st.caption("Bubble size = wins, colour = win rate.")

    left, right = st.columns([1.35, 1], gap="large")
    with left:
        st.subheader("Record by circuit")
        agg["flag"] = agg["country"].map(circuits.flag_url)
        agg["years"] = agg.apply(lambda r: f"{r['first']}–{r['last']}" if r["first"] != r["last"] else str(r["first"]), axis=1)
        st.dataframe(
            agg[["flag", "circuit", "years", "starts", "wins", "podiums", "poles", "win_rate", "best"]],
            hide_index=True, width="stretch", row_height=36, height=36 * min(len(agg), 18) + 40,
            column_config={
                "flag": st.column_config.ImageColumn("", width="small"),
                "circuit": st.column_config.TextColumn("Circuit", width="medium"), "years": "Years",
                "starts": st.column_config.NumberColumn("Starts", width="small"),
                "wins": st.column_config.NumberColumn("Wins", width="small"),
                "podiums": st.column_config.NumberColumn("Podiums", width="small"),
                "poles": st.column_config.NumberColumn("Poles", width="small"),
                "win_rate": st.column_config.ProgressColumn("Win rate", format="percent", min_value=0, max_value=1),
                "best": st.column_config.NumberColumn("Best", format="P%d", width="small"),
            })
    with right:
        st.subheader("Year by year at one track")
        pick = st.selectbox("Circuit", agg["circuit"].tolist(), index=0, label_visibility="collapsed")
        at = g[g["circuit"] == pick].copy()
        feat = circuits.match(pick)
        if feat:
            st.markdown(f'<div class="track-box" style="border-radius:14px;min-height:180px">'
                        f'{circuits.outline_svg(feat, 420, 190, "#F2F2F5", stroke_width=4, dot=A)}</div>',
                        unsafe_allow_html=True)
        at["label"] = at.apply(lambda r: result_label(r), axis=1)
        at["y"] = at["position"].where(at["result"] == "Finished")
        fig = go.Figure(go.Bar(
            x=at["year"].astype(str), y=at["y"].map(lambda p: 26 - p if pd.notna(p) else 0.6),
            text=at["label"], textposition="outside", cliponaxis=False,
            marker_color=[GOLD if p == 1 else (A if pd.notna(p) and p <= 3 else "#4A4A5C") for p in at["y"]],
            customdata=at[["category", "event"]],
            hovertemplate="%{x} · %{text}<br>%{customdata[1]} (%{customdata[0]})<extra></extra>"))
        fig.update_yaxes(visible=False, range=[0, 28])
        fig.update_layout(xaxis_title=None, showlegend=False, xaxis_type="category")
        st.plotly_chart(style_fig(fig, 300), width="stretch")


# ---------- rivals page ----------

def render_rivals() -> None:
    st.markdown('<div class="eyebrow">Career head to head</div><div class="page-title">Rivals</div>'
                '<div class="page-sub">Every Grand Prix both riders started, across all classes.</div>',
                unsafe_allow_html=True)
    res = career.results()
    gp_res = res[res["session"] == "RAC"]
    my_races = gp_res[gp_res["id"] == career.me()][["year", "round"]]
    shared = gp_res.merge(my_races, on=["year", "round"])
    shared = shared[(shared["id"] != career.me()) & (shared["result"] != "DNS")]
    counts = shared.groupby("id").agg(n=("year", "size"), name=("rider", "last"), cons=("constructor", "last"),
                                      team=("team", "last"), number=("number", "last"),
                                      first=("year", "min"), last=("year", "max"),
                                      wins=("position", lambda p: int((p == 1).sum()))).reset_index()
    counts = counts[counts["n"] >= 15]
    counts["score"] = counts["n"] + counts["wins"] * 6
    counts = counts.sort_values("score", ascending=False)
    names = [f"{r.name} · {r.n} races ({r.first}–{r.last})" for r in counts.itertuples()]
    defaults = ["Valentino Rossi", "Jorge Lorenzo", "Dani Pedrosa", "Andrea Dovizioso", "Francesco Bagnaia"]
    idx = next((i for i, r in enumerate(counts.itertuples()) if r.name == defaults[0]), 0)
    pick = st.selectbox("Rival", names, index=idx, label_visibility="collapsed")
    rival = counts.iloc[names.index(pick)]

    m = career.head_to_head(rival["id"], gp_res)
    last_year = int(m["year"].max())
    a, b = st.columns(2)
    sa, sb = duel_stats(m, ""), duel_stats(m, "_r")
    my_last = m.iloc[-1]
    with a:
        extra = (f'<div class="stat-row" style="margin-top:6px"><span><b>{len(m)}</b> shared races</span>'
                 f'<span><b>{sa["Finished ahead"]}</b> times ahead</span></div>')
        st.markdown(rider_card(career.me(), "Marc Márquez", my_last["team"], my_last["constructor"], 93,
                               year=last_year, extra=extra), unsafe_allow_html=True)
    with b:
        extra = (f'<div class="stat-row" style="margin-top:6px"><span><b>{int(rival["first"])}–{int(rival["last"])}</b></span>'
                 f'<span><b>{sb["Finished ahead"]}</b> times ahead</span></div>')
        st.markdown(rider_card(rival["id"], rival["name"], rival["team"], rival["cons"], rival["number"],
                               year=last_year, extra=extra), unsafe_allow_html=True)

    cb = design.constructor_color(rival["cons"])
    if cb in (A, design.constructor_color("Ducati"), design.constructor_color("Honda")):
        cb = "#FFFFFF"
    st.markdown(h2h_block("Márquez", rival["name"], A, cb, sa, sb, {"Avg finish", "DNFs"}), unsafe_allow_html=True)

    # Seasons both were classified in the same championship
    stt = career.standings()
    both = stt[stt["id"].isin([career.me(), rival["id"]])].pivot_table(index="year", columns="id", values="position")
    both = both.dropna()
    if not both.empty:
        ahead = int((both[career.me()] < both[rival["id"]]).sum())
        st.markdown(f'<div class="page-sub">Championship: Márquez finished ahead in <b>{ahead}</b> of '
                    f'<b>{len(both)}</b> seasons they shared.</div>', unsafe_allow_html=True)

    left, right = st.columns([1.4, 1], gap="large")
    with left:
        st.subheader("The running score")
        m = m.assign(n=range(1, len(m) + 1), mm=m["mm_ahead"].cumsum(),
                     rv=(~m["mm_ahead"] & ~m["both_out"]).cumsum())
        m["label"] = m["event"] + " " + m["year"].astype(str)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=m["date"], y=m["mm"], name="Márquez ahead", line=dict(color=A, width=3),
                                 customdata=m["label"], hovertemplate="%{customdata}<br>Márquez %{y}<extra></extra>"))
        fig.add_trace(go.Scatter(x=m["date"], y=m["rv"], name=f"{rival['name']} ahead", line=dict(color=cb, width=3),
                                 customdata=m["label"], hovertemplate=f"%{{customdata}}<br>{esc(rival['name'])} %{{y}}<extra></extra>"))
        fig.update_layout(yaxis_title="Times finished ahead (cumulative)", xaxis_title=None, hovermode="x unified",
                          legend=dict(orientation="h", y=1.1, x=0))
        st.plotly_chart(style_fig(fig, 380), width="stretch")
    with right:
        st.subheader("Shared podiums")
        pod = m[(m["position"] <= 3) & (m["position_r"] <= 3)].copy()
        if pod.empty:
            st.info("They never shared a podium.")
        else:
            pod["race"] = pod["event"] + " " + pod["year"].astype(str)
            pod["Márquez"] = "P" + pod["position"].astype(int).astype(str)
            pod[split_name(rival["name"])[1]] = "P" + pod["position_r"].astype(int).astype(str)
            st.dataframe(pod[["race", "Márquez", split_name(rival["name"])[1]]].iloc[::-1], hide_index=True,
                         width="stretch", height=340)
            one_two = pod[(pod["position"] + pod["position_r"]) == 3]
            st.caption(f"{len(pod)} shared podiums, {len(one_two)} of them one-two finishes "
                       f"({int((one_two['position'] == 1).sum())} with Márquez on top).")


# ---------- crashes & injuries page ----------

def longest_run(flags: list[bool], labels: list[str]) -> tuple[int, str, str]:
    best, cur, start, span = 0, 0, 0, ("", "")
    for i, f in enumerate(flags):
        cur = cur + 1 if f else 0
        if cur == 1:
            start = i
        if cur > best:
            best, span = cur, (labels[start], labels[i])
    return best, *span


def render_crashes() -> None:
    st.markdown('<div class="eyebrow">The price of riding on the limit</div><div class="page-title">Crashes &amp; injuries</div>'
                '<div class="page-sub">Retirements and missed races counted from the official results, with the stories '
                'behind the big ones.</div>', unsafe_allow_html=True)
    r = career.races()
    res = career.results()
    winners = res[res["position"] == 1].drop_duplicates(["year", "round", "session"])
    win_laps = {(y, rd, ss): l for y, rd, ss, l in zip(winners["year"], winners["round"], winners["session"], winners["laps"])}
    g = r[r["session"] == "RAC"]
    spr = r[r["session"] == "SPR"]
    out = r[r["result"].isin(["DNF", "DSQ", "Excluded"])].copy()
    labels = [f"{e} {y}" for e, y in zip(g["event"], g["year"])]
    run, run_from, run_to = longest_run((g["result"] == "Absent").tolist(), labels)
    started = g[g["started"]]
    finish_rate = (started["result"] == "Finished").mean()

    tiles = [
        (int((g["result"] == "DNF").sum()), "GP retirements", f"of {len(started)} Grands Prix started"),
        (int((spr["result"] == "DNF").sum()), "Sprint retirements", f"of {int(spr['started'].sum())} sprints started"),
        (int((g["result"] == "Absent").sum()), "Grands Prix missed", "absences, all classes"),
        (run, "longest absence", f"{run_from} → {run_to}"),
        (f"{finish_rate:.0%}", "finish rate", "Grands Prix started and finished"),
        (int((g["result"] == "DSQ").sum()), "disqualification", "Phillip Island 2013"),
    ]
    st.markdown('<div class="kpis" style="grid-template-columns:repeat(6,1fr)">' + "".join(
        f'<div class="kpi"><div class="v">{v}</div><div class="l">{esc(l)}</div><div class="s">{esc(s)}</div></div>'
        for v, l, s in tiles) + "</div>", unsafe_allow_html=True)

    st.subheader("Season by season")
    rows = []
    for y in sorted(r["year"].unique()):
        rows += [{"year": y, "what": "GP retirement", "n": int(((g["year"] == y) & (g["result"] == "DNF")).sum())},
                 {"year": y, "what": "Sprint retirement", "n": int(((spr["year"] == y) & (spr["result"] == "DNF")).sum())},
                 {"year": y, "what": "GP missed", "n": int(((g["year"] == y) & (g["result"] == "Absent")).sum())}]
    fig = px.bar(pd.DataFrame(rows), x="year", y="n", color="what",
                 color_discrete_map={"GP retirement": A, "Sprint retirement": "#FF9C84", "GP missed": "#4A4A5C"})
    fig.update_traces(marker_line_width=0)
    for y, label in ((2011, "Sepang crash"), (2020, "broken arm"), (2022, "double vision · 4th surgery"),
                     (2023, "hand fracture"), (2025, "shoulder")):
        tot = sum(x["n"] for x in rows if x["year"] == y)
        fig.add_annotation(x=y, y=tot, text=label, showarrow=False, yshift=12, font=dict(size=11, color="#A0A0B0"))
    fig.update_layout(legend_title=None, legend=dict(orientation="h", y=1.12, x=0), xaxis=dict(dtick=1, tickangle=-45),
                      xaxis_title=None, yaxis_title="Races", bargap=.2)
    st.plotly_chart(style_fig(fig, 380), width="stretch")
    st.caption("The results record that he didn't finish, not why: most of these were crashes, a few were technical. "
               "Crashes in practice and qualifying aren't in the race results at all.")

    left, right = st.columns([1.15, 1], gap="large")
    with left:
        st.subheader("The big ones")
        kinds = ["All"] + [v[1] for v in stories.KIND_STYLE.values() if v[1] != "Title"]
        pick = st.segmented_control("Show", kinds, default="All", label_visibility="collapsed")
        items = []
        for i, s in enumerate(stories.INCIDENTS):
            colour, label = stories.KIND_STYLE[s["kind"]]
            if pick not in (None, "All") and label != pick:
                continue
            m = g[(g["year"] == s["year"]) & (g["short"] == s["short"])]
            data = ""
            if len(m):
                x = m.iloc[0]
                res_txt = {"Absent": "did not race", "DNS": "did not start"}.get(x["result"], result_label(x))
                data = (f'<div class="data"><span>{esc(x["event"])}</span><span>Race: <b>{esc(res_txt)}</b></span>'
                        f'<span>{esc(x["category"])}</span></div>')
            items.append(f'<div class="it" style="--kc:{colour};animation-delay:{.03 * len(items):.2f}s">'
                         f'<div class="top"><span class="yr">{s["year"]}</span><span class="kind">{label}</span></div>'
                         f'<h4>{esc(s["title"])}</h4><p>{esc(s["text"])}</p>{data}</div>')
        st.markdown(f'<div class="tl">{"".join(items)}</div>', unsafe_allow_html=True)
    with right:
        st.subheader("Every retirement")
        out["race_laps"] = [win_laps.get((y, rd, s)) for y, rd, s in zip(out["year"], out["round"], out["session"])]
        out["Out"] = [f"lap {int(l) + 1} of {int(t)}" if pd.notna(l) and pd.notna(t) and l < t else "–"
                      for l, t in zip(out["laps"], out["race_laps"])]
        view = pd.DataFrame({
            "Season": out["year"], "Race": out["event"], "Session": out["session"].map({"RAC": "GP", "SPR": "Sprint"}),
            "Class": out["category"], "Grid": pd.to_numeric(out["grid"], errors="coerce"), "Out on": out["Out"], "Result": out["result"],
        }).iloc[::-1]
        st.dataframe(view, hide_index=True, width="stretch", height=560, row_height=34,
                     column_config={"Season": st.column_config.NumberColumn(format="%d", width="small"),
                                    "Grid": st.column_config.NumberColumn(format="%d", width="small")})
        circ = out[out["session"] == "RAC"].groupby("circuit").size().sort_values(ascending=False).head(1)
        if len(circ):
            st.caption(f"Most GP retirements at one track: {circ.index[0]} ({int(circ.iloc[0])}).")


# ---------- facts page ----------

def render_facts() -> None:
    raw = career.raw()
    st.markdown('<div class="eyebrow">Did you know</div><div class="page-title">Facts &amp; numbers</div>'
                '<div class="page-sub">The numbers are counted from the results; the stories are the ones every fan knows.</div>',
                unsafe_allow_html=True)
    g = career.gp()
    r = career.races()
    res = career.results()
    started = g[g["started"]]
    wins = started[started["win"]].sort_values("date")
    motogp = started[started["category"] == "MotoGP"]
    born = pd.Timestamp(raw["rider"]["birth_date"])

    gaps = wins["date"].diff()
    gi = gaps.idxmax()
    gap_days = int(gaps.max().days)
    gap_from = wins.loc[wins.index[wins.index.get_loc(gi) - 1]]
    gap_to = wins.loc[gi]
    title_2013 = g[g["year"] == 2013]["date"].max()
    age_days = (title_2013 - born).days
    laps = int(r.loc[r["started"], "laps"].fillna(0).sum())
    my = res[res["id"] == career.me()][["year", "round", "session", "position"]]
    podium_mates = res[(res["position"] <= 3) & (res["id"] != career.me())].merge(
        my[my["position"] <= 3][["year", "round", "session"]], on=["year", "round", "session"])
    mate = podium_mates.groupby("rider").size().sort_values(ascending=False)
    lowest = wins.loc[wins["grid"].idxmax()]
    bikes = wins["constructor"].dropna().unique()

    numbers = [
        (f"{gap_days:,}", "days between two wins",
         f"{gap_from['event']} {gap_from['year']} → {gap_to['event']} {gap_to['year']}: his longest wait between two wins."),
        (f"{age_days // 365} y {age_days % 365} d", "his age at the end of 2013",
         "The youngest premier-class champion, in his rookie season."),
        (f"{motogp['win'].mean():.0%}", "of MotoGP starts won", f"{int(motogp['win'].sum())} wins from {len(motogp)} starts."),
        (f"{laps:,}", "racing laps", "Completed in Grands Prix and sprints, all classes."),
        (str(wins["country"].nunique()), "countries he won in", f"at {wins['circuit'].nunique()} different circuits."),
        (str(len(bikes)), "manufacturers he won on", ", ".join(sorted(bikes)) + "."),
        (f"{int(mate.iloc[0])}", f"podiums shared with {mate.index[0]}", "His most frequent podium companion."),
        (f"P{int(lowest['grid'])}", "furthest back for a win", f"{lowest['event']} {lowest['year']} (grid from qualifying)."),
    ]
    for start in range(0, len(numbers), 4):
        cols = st.columns(4)
        for i, (col, (big, h, p)) in enumerate(zip(cols, numbers[start:start + 4])):
            col.markdown(f'<div class="fact" style="animation-delay:{.04 * (start + i):.2f}s"><div class="n">{start + i + 1:02d}</div>'
                         f'<div class="big">{esc(big)}</div><h4>{esc(h)}</h4><p>{esc(p)}</p></div>', unsafe_allow_html=True)
        st.write("")

    st.subheader("Stories")
    cols = st.columns(len(stories.FACTS))
    for i, (col, (h, p)) in enumerate(zip(cols, stories.FACTS)):
        col.markdown(f'<div class="fact"><div class="n">{i + 1:02d}</div><h4 style="margin-top:0">{esc(h)}</h4>'
                     f'<p>{esc(p)}</p></div>', unsafe_allow_html=True)


# ---------- news page ----------

@st.cache_data(ttl=1800, show_spinner=False)
def cached_news(topic: str) -> list[dict]:
    return news.headlines(topic)


def ago(when) -> str:
    if when is None:
        return ""
    delta = dt.datetime.now(dt.timezone.utc) - when
    if delta.days >= 30:
        return when.strftime("%d %b %Y")
    if delta.days >= 1:
        return f"{delta.days} day{'s' if delta.days > 1 else ''} ago"
    hours = delta.seconds // 3600
    return f"{hours} hour{'s' if hours != 1 else ''} ago" if hours else "just now"


def render_news() -> None:
    st.markdown('<div class="eyebrow">Live from the press</div><div class="page-title">News</div>'
                '<div class="page-sub">The latest headlines about Marc Márquez, refreshed every 30 minutes. '
                'Each card opens the full story at the publisher.</div>', unsafe_allow_html=True)
    topic = st.segmented_control("Topic", list(news.TOPICS), default="Latest", label_visibility="collapsed") or "Latest"
    try:
        with st.spinner("Fetching headlines…"):
            items = cached_news(topic)
    except Exception as e:  # network down, feed changed
        st.warning(f"Couldn't load the news right now ({e.__class__.__name__}). Try again in a minute.")
        return
    if not items:
        st.info("No headlines for this topic right now.")
        return
    cards = []
    for i, x in enumerate(items):
        src = x["source"] or "News"
        cards.append(f'<a class="ncard{" lead" if i == 0 else ""}" href="{esc(x["link"])}" target="_blank" rel="noopener" '
                     f'style="animation-delay:{min(i, 12) * .03:.2f}s"><div class="src"><i>{esc(src[:1].upper())}</i>'
                     f'{esc(src)} · {esc(ago(x["date"]))}</div><div class="t">{esc(x["title"])}</div></a>')
    st.markdown(f'<div class="news">{"".join(cards)}</div>', unsafe_allow_html=True)
    st.caption("Headlines via Google News search, for personal use. Stories belong to their publishers.")


# ---------- all races page ----------

RACES_CSS = """
<style>
.rl-filters [data-baseweb="tag"] { max-width: 90px; }
.rl-season { display: flex; align-items: center; gap: 18px; margin: 34px 0 10px; padding: 16px 20px; border-radius: 16px;
             background: linear-gradient(90deg, color-mix(in srgb, var(--tc) 28%, #15151C), #15151C 70%);
             border: 1px solid #262632; border-left: 5px solid var(--tc); position: sticky; top: 56px; z-index: 5; }
.rl-season .y { font-size: 2.4rem; font-weight: 900; font-style: italic; line-height: 1; }
.rl-season .t { line-height: 1.25; } .rl-season .t b { font-size: 1.05rem; } .rl-season .t small { color: #A0A0B0; display: block; }
.rl-season .sum { margin-left: auto; display: flex; gap: 22px; }
.rl-season .sum div { text-align: center; line-height: 1; } .rl-season .sum b { font-size: 1.4rem; font-weight: 900; display: block; }
.rl-season .sum small { color: #8A8A99; font-size: .62rem; letter-spacing: .14em; text-transform: uppercase; font-weight: 700; }
.rl-season .champ { background: #F5C542; color: #111; font-weight: 900; font-size: .7rem; letter-spacing: .12em;
                    padding: 4px 10px; border-radius: 99px; text-transform: uppercase; }
.rl-row { display: grid; grid-template-columns: 44px 34px 64px minmax(0, 1fr) 92px 110px 58px 64px minmax(0, 180px);
          align-items: center; gap: 14px; padding: 10px 16px; border-radius: 12px; background: #15151C;
          border: 1px solid #1F1F29; margin-bottom: 6px; transition: border-color .15s, background .15s; }
.rl-row:hover { border-color: #3A3A48; background: #191921; }
.rl-row.win { background: linear-gradient(90deg, rgba(245,197,66,.10), #15151C 45%); border-color: rgba(245,197,66,.25); }
.rl-row.missed { opacity: .55; }
.rl-row .rnd { color: #6E6E80; font-weight: 800; font-size: .8rem; text-align: center; }
.rl-row .rnd b { display: block; color: #C8C8D4; font-size: 1.05rem; }
.rl-row img.flag { width: 30px; height: 20px; object-fit: cover; border-radius: 3px; box-shadow: 0 0 0 1px rgba(255,255,255,.12); }
.rl-row .trk { height: 40px; display: flex; align-items: center; justify-content: center; }
.rl-row .trk svg { width: 64px; height: 40px; overflow: visible; }
.rl-row:hover .trk svg path.c { stroke: #ACC; }
.rl-row .ev { min-width: 0; } .rl-row .ev b { display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.rl-row .ev small { color: #8A8A99; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; display: block; }
.rl-row .grid { color: #A0A0B0; font-size: .85rem; } .rl-row .grid b { color: #fff; }
.rl-row .grid .pole { color: #F5C542; font-weight: 800; }
.badge { display: inline-flex; align-items: center; justify-content: center; min-width: 52px; height: 32px; padding: 0 10px;
         border-radius: 9px; font-weight: 900; font-size: 1rem; background: #262632; color: #fff; }
.badge.p1 { background: #F5C542; color: #111; } .badge.pod { background: #ACC; }
.badge.top10 { background: #2E2E3C; } .badge.dnf { background: transparent; border: 1.5px solid #FF9C84; color: #FF9C84; font-size: .8rem; }
.badge.out { background: transparent; border: 1.5px dashed #4A4A5C; color: #6E6E80; font-size: .75rem; }
.badge.sm { min-width: 38px; height: 24px; font-size: .78rem; border-radius: 7px; padding: 0 7px; }
.rl-row .res { display: flex; align-items: center; gap: 6px; }
.rl-row .res .spr { display: flex; flex-direction: column; align-items: center; gap: 1px; }
.rl-row .res .spr i { font-style: normal; font-size: .55rem; letter-spacing: .12em; color: #6E6E80; font-weight: 800; }
.rl-row .pts { font-weight: 800; text-align: right; } .rl-row .pts small { color: #6E6E80; font-weight: 600; }
.rl-row .ic { display: flex; gap: 5px; }
.rl-row .ic span { font-size: .62rem; font-weight: 900; padding: 3px 6px; border-radius: 5px; letter-spacing: .06em; }
.rl-row .ic .pl { background: rgba(245,197,66,.16); color: #F5C542; } .rl-row .ic .fl { background: rgba(176,132,255,.16); color: #B084FF; }
.rl-row .wn { color: #8A8A99; font-size: .82rem; min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.rl-row .wn b { color: #C8C8D4; font-weight: 700; }
.rl-head { display: grid; grid-template-columns: 44px 34px 64px minmax(0, 1fr) 92px 110px 58px 64px minmax(0, 180px); gap: 14px;
           padding: 0 16px 4px; color: #6E6E80; font-size: .62rem; letter-spacing: .14em; text-transform: uppercase; font-weight: 800; }
.rl-legend { display: flex; flex-wrap: wrap; gap: 16px; align-items: center; color: #8A8A99; font-size: .8rem; margin: 6px 0 4px; }
.rl-legend span { display: inline-flex; align-items: center; gap: 6px; }
@media (max-width: 1100px) { .rl-row, .rl-head { grid-template-columns: 40px 30px 52px minmax(0,1fr) 110px 54px; }
  .rl-row .grid, .rl-row .ic, .rl-row .wn, .rl-head .hide { display: none; } .rl-season .sum { display: none; } }
</style>
""".replace("#ACC", A)


def result_badge(r: dict | None, small: bool = False) -> str:
    sm = " sm" if small else ""
    if r is None:
        return ""
    res, pos = r.get("result"), r.get("position")
    if res == "Finished" and pd.notna(pos):
        p = int(pos)
        cls = "p1" if p == 1 else "pod" if p <= 3 else "top10" if p <= 10 else ""
        return f'<span class="badge {cls}{sm}">P{p}</span>'
    if res in ("Absent", "DNS"):
        return f'<span class="badge out{sm}">{"DNS" if res == "DNS" else "OUT"}</span>'
    return f'<span class="badge dnf{sm}">{esc(res)}</span>'


@st.cache_data(show_spinner=False)
def track_icon(circuit: str) -> str:
    """Small outline of the circuit for the race log (empty where no outline exists)."""
    return circuits.outline_svg(circuits.match(circuit), 64, 40, "#C8C8D4", stroke_width=2, pad=3)


@st.cache_data(show_spinner=False)
def circuit_country() -> dict[str, str]:
    """Country of each circuit, for events without one (the 'European' GP is coded EU)."""
    r = career.races()
    r = r[r["country"].map(lambda c: bool(circuits.flag_url(c)))]
    return r.groupby("circuit")["country"].agg(lambda c: c.mode().iat[0]).to_dict()


def race_row(gp: dict | None, spr: dict | None) -> str:
    main = gp or spr
    started = main["result"] not in ("Absent", "DNS")
    cls = "win" if main.get("position") == 1 and main["result"] == "Finished" else ("missed" if not started else "")
    grid = ""
    if started and pd.notna(main.get("grid")):
        grid = f'from <b>P{int(main["grid"])}</b>'
        if main.get("pole"):
            grid = '<span class="pole">● Pole</span>'
    elif not started:
        grid = "did not race"
    res = result_badge(gp)
    if spr is not None and gp is not None:
        res += f'<div class="spr"><i>SPRINT</i>{result_badge(spr, small=True)}</div>'
    elif gp is None:
        res = f'{result_badge(spr)}<div class="spr"><i>SPRINT</i></div>'
    pts = sum(float(x["points"]) for x in (gp, spr) if x is not None and pd.notna(x.get("points")))
    icons = ("<span class='pl'>POLE</span>" if main.get("pole") else "") + \
            ("<span class='fl'>FL</span>" if (gp or {}).get("fastest_lap") else "")
    if main.get("position") == 1 and main["result"] == "Finished":
        winner = "<b>Won it</b>"
    else:
        winner = f'won by <b>{esc(main.get("winner") or "?")}</b>' if main.get("winner") else ""
    flag = circuits.flag_url(main.get("country")) or circuits.flag_url(circuit_country().get(main["circuit"]))
    date = pd.Timestamp(main["date"]).strftime("%d %b")
    return (f'<div class="rl-row {cls}"><div class="rnd">R<b>{int(main["round"])}</b></div>'
            + (f'<img class="flag" src="{esc(flag)}" alt="">' if flag else '<span></span>')
            + f'<div class="trk" title="{esc(main["circuit"])}">{track_icon(main["circuit"])}</div>' +
            f'<div class="ev"><b>{esc(main["event"])}</b><small>{esc(main["circuit"])} · {date}</small></div>'
            f'<div class="grid">{grid}</div><div class="res">{res}</div>'
            f'<div class="pts">{pts:g}<small> pts</small></div><div class="ic">{icons}</div>'
            f'<div class="wn">{winner}</div></div>')


def render_all_races() -> None:
    st.markdown(RACES_CSS, unsafe_allow_html=True)
    st.markdown('<div class="eyebrow">The complete record</div><div class="page-title">Every race</div>'
                '<div class="page-sub">Every Grand Prix and sprint of his career, season by season.</div>',
                unsafe_allow_html=True)
    r = career.races().copy()
    years = sorted(r["year"].unique())
    st.markdown('<div class="rl-filters">', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns([2.2, 1.4, 1.4, 1.2])
    y0, y1 = c1.select_slider("Seasons", options=years, value=(years[0], years[-1]))
    cat = c2.segmented_control("Class", ["All", *CAT_ORDER], default="All")
    sess = c3.segmented_control("Sessions", ["GP", "GP + Sprint"], default="GP + Sprint")
    outcome = c4.selectbox("Show", ["All races", "Wins", "Podiums", "Poles", "DNF", "Missed"])
    view_mode = st.segmented_control("View", ["Race log", "Table"], default="Race log", label_visibility="collapsed")
    st.markdown("</div>", unsafe_allow_html=True)

    r = r[(r["year"] >= y0) & (r["year"] <= y1)]
    if cat and cat != "All":
        r = r[r["category"] == cat]
    if sess != "GP + Sprint":
        r = r[r["session"] == "RAC"]
    keep = {"All races": r["year"] > 0, "Wins": r["win"] == True, "Podiums": r["podium"] == True,  # noqa: E712
            "Poles": r["pole"] == True, "DNF": r["result"] == "DNF",  # noqa: E712
            "Missed": r["result"].isin(["Absent", "DNS"])}[outcome]
    r = r[keep.fillna(False)]
    gps = r[r["session"] == "RAC"]
    st.markdown(f'<div class="page-sub"><b>{len(gps)}</b> Grands Prix · <b>{int((gps["win"] == True).sum())}</b> wins · '  # noqa: E712
                f'<b>{int((gps["podium"] == True).sum())}</b> podiums · <b>{int(gps["pole"].sum())}</b> poles'  # noqa: E712
                + (f' · <b>{int((r["session"] == "SPR").sum())}</b> sprints' if (r["session"] == "SPR").any() else "")
                + '</div>', unsafe_allow_html=True)
    if r.empty:
        st.info("No race matches these filters.")
        return

    if view_mode == "Table":
        view = pd.DataFrame({
            "Date": r["date"].dt.date, "Season": r["year"], "Rnd": r["round"], "Class": r["category"],
            "Session": r["session"].map({"RAC": "GP", "SPR": "Sprint"}), "Flag": r["country"].map(circuits.flag_url),
            "Event": r["event"], "Circuit": r["circuit"], "Bike": r["constructor"].fillna(""),
            "Grid": r["grid"], "Result": [result_label(x) if x["result"] != "Absent" else "Missed"
                                          for x in r.to_dict("records")],
            "Pts": r["points"].fillna(0), "Pole": r["pole"].map(lambda b: "●" if b else ""),
            "Fast lap": r["fastest_lap"].map(lambda b: "●" if b else ""), "Winner": r["winner"].fillna(""),
        }).iloc[::-1]
        st.dataframe(view, hide_index=True, width="stretch", height=640, row_height=34,
                     column_config={"Flag": st.column_config.ImageColumn("", width=40),
                                    "Season": st.column_config.NumberColumn(format="%d", width="small"),
                                    "Rnd": st.column_config.NumberColumn(width="small"),
                                    "Grid": st.column_config.NumberColumn(format="%d", width="small"),
                                    "Pts": st.column_config.NumberColumn(format="%g", width="small")})
        st.download_button("Download CSV", view.drop(columns=["Flag"]).to_csv(index=False).encode("utf-8"),
                           "marquez_races.csv", "text/csv")
        return

    st.markdown(
        '<div class="rl-legend">'
        f'<span>{result_badge({"result": "Finished", "position": 1}, True)} win</span>'
        f'<span>{result_badge({"result": "Finished", "position": 2}, True)} podium</span>'
        f'<span>{result_badge({"result": "Finished", "position": 7}, True)} points</span>'
        f'<span>{result_badge({"result": "DNF"}, True)} retired</span>'
        f'<span>{result_badge({"result": "Absent"}, True)} missed (injury)</span>'
        "<span><b style='color:#F5C542'>POLE</b>&nbsp;pole position</span>"
        "<span><b style='color:#B084FF'>FL</b>&nbsp;fastest lap</span></div>", unsafe_allow_html=True)

    seasons = career.seasons().set_index("year")
    newest_first = st.toggle("Newest first", value=True)
    for year in sorted(r["year"].unique(), reverse=newest_first):
        yr = r[r["year"] == year]
        srow = seasons.loc[year]
        tc = design.team_color(srow["team"], srow["constructor"])
        pos = srow["position"]
        champ = '<span class="champ">World champion</span>' if srow["champion"] else ""
        head = (f'<div class="rl-season" style="--tc:{tc}"><div class="y">{year}</div>'
                f'<div class="t"><b>{esc(srow["team"] or "")}</b><small>{esc(srow["category"])} · '
                f'{esc(srow["constructor"] or "")}{" · " + ordinal(pos) + " in the championship" if pd.notna(pos) else ""}</small></div>'
                f'{champ}<div class="sum"><div><b>{int(srow["wins"])}</b><small>wins</small></div>'
                f'<div><b>{int(srow["podiums"])}</b><small>podiums</small></div>'
                f'<div><b>{int(srow["poles"])}</b><small>poles</small></div>'
                f'<div><b>{srow["points"]:g}</b><small>points</small></div></div></div>')
        rows = []
        order = yr.sort_values("date", ascending=not newest_first)["round"].drop_duplicates()
        for rnd in order:
            sub = yr[yr["round"] == rnd]
            gp = sub[sub["session"] == "RAC"]
            spr = sub[sub["session"] == "SPR"]
            rows.append(race_row(gp.iloc[0].to_dict() if len(gp) else None,
                                 spr.iloc[0].to_dict() if len(spr) else None))
        header = ('<div class="rl-head"><div>Rnd</div><div></div><div>Track</div><div>Grand Prix</div><div class="hide">Grid</div>'
                  '<div>Result</div><div style="text-align:right">Points</div><div class="hide"></div>'
                  '<div class="hide">Winner</div></div>')
        st.markdown(head + header + "".join(rows), unsafe_allow_html=True)


# ---------- the story (home) ----------

STORY_CSS = """
<style>
/* scroll-driven reveal where the browser supports it (Chrome, Edge); plain fade-in elsewhere */
.reveal { animation: rise .7s ease-out both; }
@supports (animation-timeline: view()) {
  .reveal { animation: reveal linear both; animation-timeline: view(); animation-range: entry 0% cover 28%; }
}
@keyframes reveal { from { opacity: 0; transform: translateY(40px); } to { opacity: 1; transform: none; } }

.mast { position: relative; overflow: hidden; border-radius: 22px; min-height: 560px; margin: -10px 0 26px;
        display: grid; grid-template-columns: 1.15fr 1fr; border: 1px solid #262632;
        background: radial-gradient(80% 110% at 80% 110%, color-mix(in srgb, #ACC 60%, transparent), transparent 60%),
                    linear-gradient(135deg, #0F0F14 35%, #22121A); }
.mast .num { position: absolute; right: -30px; bottom: -120px; font-size: 34rem; font-weight: 900; font-style: italic; line-height: 1;
             color: transparent; -webkit-text-stroke: 2px rgba(255,255,255,.07); }
.mast .txt { position: relative; z-index: 2; padding: 46px 48px; display: flex; flex-direction: column; }
.mast .dates { color: #ACC; font-weight: 800; letter-spacing: .22em; font-size: .78rem; text-transform: uppercase; }
.mast h1 { color: #fff !important; font-size: 5.2rem !important; line-height: .9 !important; margin: 14px 0 0 !important; padding: 0 !important; text-transform: uppercase; }
.mast h1 .acc { color: #ACC; display: block; }
.mast .dek { color: #C8C8D4; font-size: 1.25rem; line-height: 1.45; max-width: 520px; margin-top: 18px; }
.mast .chips { display: flex; flex-wrap: wrap; gap: 8px; margin-top: auto; padding-top: 28px; }
.mast .chips a { text-decoration: none !important; color: #E6E6EE !important; font-size: .8rem; font-weight: 700; padding: 6px 12px;
                 border-radius: 99px; background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.12); transition: .2s; }
.mast .chips a:hover { background: #ACC; border-color: #ACC; }
.mast .chips a b { color: #ACC; margin-right: 6px; } .mast .chips a:hover b { color: #fff; }
.mast .pic { position: relative; z-index: 1; display: flex; align-items: flex-end; justify-content: center; }
.mast .pic img { max-height: 560px; max-width: 100%; object-fit: contain; filter: drop-shadow(0 20px 40px rgba(0,0,0,.6)); }
.scroll-cue { color: #8A8A99; font-size: .75rem; letter-spacing: .2em; text-transform: uppercase; margin-top: 16px; }

.ribbon-h { display: flex; align-items: baseline; gap: 12px; margin: 4px 0 10px; }
.ribbon-h b { font-size: 1.35rem; font-weight: 900; }
.ribbon-h .live { color: #ACC; font-size: .72rem; font-weight: 800; letter-spacing: .16em; text-transform: uppercase; }
.ribbon-h .live::before { content: "●"; margin-right: 6px; animation: blink 1.6s infinite; }
@keyframes blink { 50% { opacity: .25; } }
.ribbon { display: grid; grid-template-columns: 1.4fr 1fr 1fr; gap: 12px; margin-bottom: 8px; }
.ribbon .ncard.lead { grid-column: auto; }

.chapter { display: grid; grid-template-columns: 1fr 1.15fr; gap: 0; margin: 70px 0 18px; border-radius: 22px; overflow: hidden;
           background: #15151C; border: 1px solid #23232E; min-height: 440px; }
.chapter.flip { grid-template-columns: 1.15fr 1fr; }
.chapter.flip .art { order: 2; }
.chapter .art { position: relative; display: flex; align-items: flex-end; justify-content: center; overflow: hidden;
                background: radial-gradient(90% 100% at 50% 100%, color-mix(in srgb, var(--tc) 70%, transparent), #101016 75%); }
.chapter .art img.bust { height: 440px; width: auto; object-fit: contain; filter: drop-shadow(0 14px 30px rgba(0,0,0,.55)); }
.chapter .art img.bike { width: 92%; max-height: 330px; object-fit: contain; align-self: center; filter: drop-shadow(0 14px 30px rgba(0,0,0,.6)); }
.chapter .art img.full { height: 470px; width: auto; object-fit: contain; }
.chapter .art .plate93 { align-self: center; font-size: 12rem; font-weight: 900; font-style: italic; color: transparent;
                         -webkit-text-stroke: 3px rgba(255,255,255,.35); line-height: 1; }
.chapter .art .stripes { position: absolute; inset: 0;
                         background: repeating-linear-gradient(115deg, transparent 0 26px, color-mix(in srgb, var(--tc) 20%, transparent) 26px 36px); }
.chapter .art .cap { position: absolute; left: 16px; bottom: 12px; font-size: .68rem; letter-spacing: .14em; text-transform: uppercase;
                     color: rgba(255,255,255,.6); font-weight: 700; }
.chapter .body { position: relative; padding: 40px 44px; display: flex; flex-direction: column; }
.chapter .cn { position: absolute; right: 26px; top: 6px; font-size: 8rem; font-weight: 900; font-style: italic; line-height: 1;
               color: transparent; -webkit-text-stroke: 2px rgba(255,255,255,.08); }
.chapter .kick { color: #ACC; font-weight: 800; letter-spacing: .18em; font-size: .75rem; text-transform: uppercase; }
.chapter h2 { font-size: 2.7rem !important; line-height: 1.02 !important; margin: 8px 0 4px !important; padding: 0 !important; }
.chapter .yrs { color: #8A8A99; font-weight: 700; letter-spacing: .1em; margin-bottom: 14px; }
.chapter p { color: #C8C8D4; font-size: 1.08rem; line-height: 1.6; margin: 0 0 12px; max-width: 560px; }
.chapter .strip { display: flex; flex-wrap: wrap; gap: 26px; margin-top: auto; padding-top: 18px; border-top: 1px solid #262632; }
.chapter .strip div { line-height: 1; } .chapter .strip b { font-size: 2rem; font-weight: 900; display: block; }
.chapter .strip small { color: #8A8A99; font-size: .7rem; letter-spacing: .14em; text-transform: uppercase; font-weight: 700; }
.chapter .strip .gold b { color: #F5C542; }

.moments { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 12px; margin: 6px 0 10px; }
.moment { background: #1A1A23; border: 1px solid #262632; border-top: 3px solid var(--kc); border-radius: 14px; padding: 14px 16px; }
.moment .k { color: var(--kc); font-size: .68rem; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; }
.moment h4 { margin: 4px 0 6px; font-weight: 900; font-size: 1.02rem; line-height: 1.2; }
.moment p { color: #A8A8B6; font-size: .88rem; line-height: 1.45; margin: 0; }
.moment .r { margin-top: 8px; font-size: .78rem; color: #8A8A99; } .moment .r b { color: #fff; }

.quote { text-align: center; margin: 80px auto 30px; max-width: 900px; }
.quote .big { font-size: 2.6rem; font-weight: 900; line-height: 1.25; }
.quote .big em { font-style: normal; white-space: nowrap; }
.quote .big span { color: #ACC; }
.quote small { display: block; color: #8A8A99; letter-spacing: .16em; text-transform: uppercase; font-weight: 700; margin-top: 12px; }
.explore [data-testid="stPageLink"] a, div[data-testid="stPageLink"] a { background: #1A1A23; border: 1px solid #262632;
    border-radius: 12px; padding: 12px 14px; transition: border-color .2s, transform .2s; }
div[data-testid="stPageLink"] a:hover { border-color: #ACC; transform: translateY(-2px); }
@media (max-width: 1000px) { .mast, .chapter, .chapter.flip, .ribbon { grid-template-columns: 1fr; } .chapter.flip .art { order: 0; }
                             .mast h1 { font-size: 3.4rem !important; } }
</style>
""".replace("#ACC", A)

# Picture for each chapter: ("bust" | "bike" | "full" | "plate", season to take it from)
CHAPTER_ART = {1: ("plate", 2010), 2: ("bust", 2020), 3: ("bike", 2018), 4: ("bust", 2023), 5: ("bust", 2025),
               6: ("full", None)}


def chapter_art(n: int, colour: str) -> str:
    kind, year = CHAPTER_ART[n]
    rider = career.raw()["rider"]
    if kind == "full" and rider.get("latest_photo"):
        return f'<img class="full" src="{esc(rider["latest_photo"])}" alt="">'
    if kind == "bike" and career.photo_for(year)["bike"]:
        return f'<img class="bike" src="{esc(career.photo_for(year)["bike"])}" alt="race bike"><div class="cap">Race bike, {year}</div>'
    if kind == "bust" and career.photo_for(year)["pkey"]:
        return f'<img class="bust" src="{portraits.bust_url(career.photo_for(year)["pkey"])}" alt="">'
    return '<div class="stripes"></div><div class="plate93">93</div>'


def race_strip(g: pd.DataFrame) -> go.Figure:
    """Every Grand Prix of a chapter as one dot: height = finishing position."""
    g = g.reset_index(drop=True).copy()
    g["x"] = range(len(g))
    fin = g[g["result"] == "Finished"]
    out = g[g["result"].isin(["DNF", "DSQ", "Excluded"])]
    miss = g[g["result"].isin(["Absent", "DNS"])]
    fig = go.Figure()
    y = fin["position"].clip(upper=20)
    fig.add_trace(go.Scatter(
        x=fin["x"], y=y, mode="markers", name="Finished",
        marker=dict(size=[13 if p == 1 else 10 if p <= 3 else 8 for p in fin["position"]],
                    color=[GOLD if p == 1 else A if p <= 3 else "#6E6E86" for p in fin["position"]],
                    line=dict(color="#0F0F14", width=1)),
        customdata=fin[["event", "year", "position"]],
        hovertemplate="%{customdata[0]} %{customdata[1]}<br>P%{customdata[2]:.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=out["x"], y=[22.5] * len(out), mode="markers", name="DNF",
                             marker=dict(symbol="x-thin", size=9, line=dict(color="#FF9C84", width=2)),
                             customdata=out[["event", "year", "result"]],
                             hovertemplate="%{customdata[0]} %{customdata[1]}<br>%{customdata[2]}<extra></extra>"))
    fig.add_trace(go.Scatter(x=miss["x"], y=[24.5] * len(miss), mode="markers", name="Missed",
                             marker=dict(symbol="circle-open", size=7, color="#4A4A5C"),
                             customdata=miss[["event", "year"]],
                             hovertemplate="%{customdata[0]} %{customdata[1]}<br>missed<extra></extra>"))
    for yr, sub in g.groupby("year"):
        x0 = sub["x"].min()
        if x0 > 0:
            fig.add_vline(x=x0 - .5, line_color="#2A2A36", line_width=1)
        fig.add_annotation(x=(x0 + sub["x"].max()) / 2, y=-1.6, text=f"<b>{yr}</b>", showarrow=False,
                           font=dict(color="#A0A0B0", size=12))
    fig.update_yaxes(autorange="reversed", range=[25.5, -3], tickvals=[1, 3, 10, 20, 22.5, 24.5],
                     ticktext=["P1", "P3", "P10", "P20+", "DNF", "out"], gridcolor="#1F1F29", zeroline=False)
    fig.update_xaxes(visible=False)
    fig.update_layout(showlegend=False, height=230, margin=dict(l=10, r=10, t=6, b=6), template="plotly_dark",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_family="Titillium Web")
    return fig


def story_numbers() -> dict:
    """Values the chapter texts refer to."""
    g, s, raw = career.gp(), career.seasons().set_index("year"), career.raw()
    wins = g[g["win"]].sort_values("date")
    gaps = wins["date"].diff()
    started = g[g["started"]]
    last = started.iloc[-1]
    last_year = int(s.index.max())
    stats = raw["stats"]
    return {
        "wins_2010": int(s.loc[2010, "wins"]), "wins_2014": int(s.loc[2014, "wins"]),
        "points_2019": f"{s.loc[2019, 'points']:g}", "gap_days": int(gaps.max().days),
        "wins_2025": int(s.loc[2025, "wins"]), "sprint_wins_2025": int(s.loc[2025, "sprint_wins"]),
        "wins_last": int(s.loc[last_year, "wins"]),
        "pos_last": ("world champion" if s.loc[last_year, "champion"] else ordinal(s.loc[last_year, "position"])),
        "last_event": last["event"], "last_date": last["date"].strftime("%d %B %Y"),
        "last_result": result_label(last.to_dict()) if last["result"] != "Finished" else
        ("a win" if last["position"] == 1 else f"{ordinal(last['position'])} place"),
        "seasons": len(s), "starts": sum(stats["starts"].values()), "titles": sum(stats["titles"].values()),
    }


def render_story() -> None:
    st.markdown(STORY_CSS, unsafe_allow_html=True)
    raw = career.raw()
    stats = raw["stats"]
    nums = story_numbers()
    first_year, last_year = int(career.seasons()["year"].min()), int(career.seasons()["year"].max())
    hero = career.photo_for(2025)["photo"] or raw["rider"].get("latest_photo")

    hero_html = f'<img src="{esc(hero)}" alt="">' if hero else ""
    chips = "".join(f'<a href="#ch-{c["n"]}"><b>{c["n"]:02d}</b>{esc(c["title"])}</a>' for c in stories.CHAPTERS)
    st.markdown(
        f'<div class="mast"><div class="num">93</div><div class="txt">'
        f'<div class="dates">Cervera, 1993 · Grand Prix racer {first_year}–{last_year}</div>'
        f'<h1>Marc<span class="acc">Márquez</span></h1>'
        f'<div class="dek">{sum(stats["titles"].values())} world titles. {sum(stats["wins"].values())} Grand Prix wins. '
        f'A broken arm that nearly ended it all, and a comeback to the top. This is the story of number 93.</div>'
        f'<div class="chips">{chips}</div><div class="scroll-cue">Scroll to begin ↓</div></div>'
        f'<div class="pic">{hero_html}</div></div>',
        unsafe_allow_html=True)

    # Latest news first
    try:
        items = cached_news("Latest")[:3]
    except Exception:
        items = []
    if items:
        cards = "".join(
            f'<a class="ncard{" lead" if i == 0 else ""}" href="{esc(x["link"])}" target="_blank" rel="noopener">'
            f'<div class="src"><i>{esc((x["source"] or "N")[:1].upper())}</i>{esc(x["source"])} · {esc(ago(x["date"]))}</div>'
            f'<div class="t">{esc(x["title"])}</div></a>' for i, x in enumerate(items))
        st.markdown(f'<div class="ribbon-h"><b>Latest</b><span class="live">Live headlines</span></div>'
                    f'<div class="ribbon">{cards}</div>', unsafe_allow_html=True)
        st.page_link(PAGES["news"], label="All the news", icon=":material/arrow_forward:")

    g_all, seasons = career.gp(), career.seasons()
    for ch in stories.CHAPTERS:
        y0, y1 = ch["years"]
        s = seasons[(seasons["year"] >= y0) & (seasons["year"] <= y1)]
        g = g_all[(g_all["year"] >= y0) & (g_all["year"] <= y1)]
        colour = design.team_color(s["team"].iloc[-1], s["constructor"].iloc[-1])
        paras = "".join(f"<p>{esc(t.format(**nums))}</p>" for t in ch["text"])
        titles = int(s["champion"].sum())
        strip = (f'<div><b>{int(s["starts"].sum())}</b><small>starts</small></div>'
                 f'<div><b>{int(s["wins"].sum())}</b><small>wins</small></div>'
                 f'<div><b>{int(s["podiums"].sum())}</b><small>podiums</small></div>'
                 f'<div><b>{int(s["poles"].sum())}</b><small>poles</small></div>'
                 f'<div class="{"gold" if titles else ""}"><b>{titles}</b><small>title{"s" if titles != 1 else ""}</small></div>')
        yrs = f"{y0}" if y0 == y1 else f"{y0} – {y1}"
        st.markdown(
            f'<div id="ch-{ch["n"]}" class="chapter reveal{" flip" if ch["n"] % 2 == 0 else ""}" style="--tc:{colour}">'
            f'<div class="art">{chapter_art(ch["n"], colour)}</div>'
            f'<div class="body"><div class="cn">{ch["n"]:02d}</div><div class="kick">Chapter {ch["n"]} · {esc(ch["kicker"])}</div>'
            f'<h2>{esc(ch["title"])}</h2><div class="yrs">{yrs}</div>{paras}<div class="strip">{strip}</div></div></div>',
            unsafe_allow_html=True)
        st.plotly_chart(race_strip(g), width="stretch", config={"displayModeBar": False}, key=f"strip{ch['n']}")
        moments = [m for m in stories.INCIDENTS if y0 <= m["year"] <= y1]
        if moments:
            cards = []
            for m in moments:
                kc, label = stories.KIND_STYLE[m["kind"]]
                row = g[(g["year"] == m["year"]) & (g["short"] == m["short"])]
                res = ""
                if len(row):
                    x = row.iloc[0]
                    rt = {"Absent": "did not race", "DNS": "did not start"}.get(x["result"], result_label(x))
                    res = f'<div class="r">{esc(x["event"])} {m["year"]} · race: <b>{esc(rt)}</b></div>'
                cards.append(f'<div class="moment" style="--kc:{kc}"><div class="k">{label} · {m["year"]}</div>'
                             f'<h4>{esc(m["title"])}</h4><p>{esc(m["text"])}</p>{res}</div>')
            st.markdown(f'<div class="moments reveal">{"".join(cards)}</div>', unsafe_allow_html=True)

    st.markdown(
        f'<div class="quote reveal"><div class="big"><em><span>{sum(stats["titles"].values())}</span> titles</em> · '
        f'<em><span>{sum(stats["wins"].values())}</span> wins</em> · <em><span>{sum(stats["podiums"].values())}</span> podiums</em> · '
        f'<em><span>{sum(stats["poles"].values())}</span> poles</em></div><small>{first_year} – {last_year} · official career '
        f'statistics</small></div>', unsafe_allow_html=True)
    st.markdown('<div class="ribbon-h"><b>Keep exploring</b></div>', unsafe_allow_html=True)
    cols = st.columns(4)
    for col, key in zip(cols * 2, ["career", "seasons", "rivals", "crashes", "circuits", "facts", "races", "news"]):
        col.page_link(PAGES[key], label=PAGES[key].title, icon=PAGES[key].icon)


def render_season_page() -> None:
    years = sorted(career.seasons()["year"])
    champs = set(career.seasons().query("champion")["year"])
    pick = st.pills("Season", years, default=years[-1], label_visibility="collapsed",
                    format_func=lambda y: f"{y} 🏆" if y in champs else str(y))
    render_season(int(pick or years[-1]))


# ---------- layout ----------

try:
    career.raw()
except FileNotFoundError as e:
    st.error(str(e))
    st.stop()

@st.cache_resource(show_spinner=False)
def prepare_portraits() -> int:
    """The cropped photos aren't kept in the repository; a fresh deploy makes them once."""
    raw = career.raw()
    urls = [c["photo"] for c in raw["rider"]["career"] if c.get("photo")]
    urls += [r["profile"] for r in raw["riders"].values() if r.get("profile")]
    return portraits.ensure(urls)


if portraits.missing([c["photo"] for c in career.raw()["rider"]["career"] if c.get("photo")]
                     + [r["profile"] for r in career.raw()["riders"].values() if r.get("profile")]):
    with st.spinner("Preparing rider portraits (first launch only, about a minute)…"):
        prepare_portraits()


# MM_START_PAGE picks the landing page (used by the automated page tests); the story by default.
_START = os.environ.get("MM_START_PAGE", "story")


def _page(fn, key: str, title: str, icon: str):
    return st.Page(fn, title=title, icon=icon, url_path=key, default=(key == _START))


PAGES = {
    "story": _page(render_story, "story", "The story", ":material/auto_stories:"),
    "news": _page(render_news, "news", "News", ":material/newspaper:"),
    "career": _page(render_career, "career", "Career stats", ":material/insights:"),
    "seasons": _page(render_season_page, "seasons", "Seasons", ":material/calendar_month:"),
    "rivals": _page(render_rivals, "rivals", "Rivals", ":material/swords:"),
    "circuits": _page(render_circuits, "circuits", "Circuits", ":material/public:"),
    "crashes": _page(render_crashes, "crashes", "Crashes & injuries", ":material/healing:"),
    "facts": _page(render_facts, "facts", "Facts", ":material/lightbulb:"),
    "races": _page(render_all_races, "races", "Every race", ":material/table_rows:"),
}
nav = st.navigation({
    "Read": [PAGES["story"], PAGES["news"]],
    "Explore the data": [PAGES[k] for k in ("career", "seasons", "rivals", "circuits", "crashes", "facts", "races")],
})
st.logo(str(ICON), size="large")
with st.sidebar:
    st.markdown(f'<div class="brand" style="margin-top:8px">{design.brand_mark(30)}<div><b>{design.BRAND}</b>'
                f'<small>{design.TAGLINE}</small></div></div>', unsafe_allow_html=True)
nav.run()

st.sidebar.caption(f"Data: the public MotoGP results service (updated {career.raw()['built'][:10]}). "
                   "Rider photos and flags: motogp.com. News: Google News. Circuit outlines: "
                   "[f1-circuits](https://github.com/bacinger/f1-circuits) (MIT) and © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors (ODbL). Everything else is drawn by the app. "
                   "Unofficial fan project, not affiliated with MotoGP or Dorna.")
