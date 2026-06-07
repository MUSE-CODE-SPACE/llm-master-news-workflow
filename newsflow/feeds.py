"""Step 1: fetch RSS items. / 1단계: RSS 가져오기."""
import hashlib

import feedparser

from newsflow.settings import settings


def fetch(limit: int = 10) -> list[dict]:
    items = []
    for url in [u.strip() for u in settings.feeds.split(",") if u.strip()]:
        for e in feedparser.parse(url).entries[:limit]:
            items.append({
                "id": hashlib.md5(e.link.encode()).hexdigest(),
                "title": e.title,
                "link": e.link,
            })
    return items
