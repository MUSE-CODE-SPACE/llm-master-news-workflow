"""Step 4: dedup tracking (SQLite) — idempotency. / 4단계: 중복 추적(멱등성)."""
import sqlite3

from newsflow.settings import settings


def _conn():
    c = sqlite3.connect(settings.db_path)
    c.execute("CREATE TABLE IF NOT EXISTS sent (id TEXT PRIMARY KEY)")
    return c


def filter_unsent(items: list[dict]) -> list[dict]:
    with _conn() as c:
        seen = {r[0] for r in c.execute("SELECT id FROM sent").fetchall()}
    return [it for it in items if it["id"] not in seen]


def mark_sent(items: list[dict]) -> None:
    with _conn() as c:
        c.executemany("INSERT OR IGNORE INTO sent VALUES (?)", [(it["id"],) for it in items])
