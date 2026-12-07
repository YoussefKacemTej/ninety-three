"""Latest headlines about him from the Google News RSS search feed (personal, non-commercial use).

Only headlines, source names, dates and links are shown; every card links to the publisher.
"""

from __future__ import annotations

import email.utils
import urllib.parse
import xml.etree.ElementTree as ET

import requests

FEED = "https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"

TOPICS = {
    "Latest": '"Marc Márquez"',
    "Retirement": '"Marc Márquez" retirement',
    "Crashes & injuries": '"Marc Márquez" (crash OR injury OR surgery)',
    "Interviews": '"Marc Márquez" interview',
    "Official (motogp.com)": '"Márquez" site:motogp.com',
}


def headlines(topic: str, limit: int = 30) -> list[dict]:
    q = urllib.parse.quote(TOPICS.get(topic, topic))
    resp = requests.get(FEED.format(q=q), timeout=15, headers={"User-Agent": "motogp-career-dashboard/0.1"})
    resp.raise_for_status()
    root = ET.fromstring(resp.content)
    out = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        source = (item.findtext("source") or "").strip()
        if source and title.endswith(f" - {source}"):
            title = title[: -len(source) - 3]
        try:
            when = email.utils.parsedate_to_datetime(item.findtext("pubDate") or "")
        except (TypeError, ValueError):
            when = None
        out.append({"title": title, "source": source, "link": item.findtext("link"), "date": when})
    out.sort(key=lambda x: x["date"].timestamp() if x["date"] else 0, reverse=True)
    seen, unique = set(), []
    for x in out:  # the same story is often syndicated under one headline
        k = x["title"].lower()[:70]
        if k not in seen:
            seen.add(k)
            unique.append(x)
    return unique[:limit]
