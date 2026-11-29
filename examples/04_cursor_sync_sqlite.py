"""Example 4: Incremental cursor sync via GET /v1/sync/events into local SQLite."""

from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path

from client import SportsDataClient


def init_db(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS sync_state (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS events (
            id TEXT PRIMARY KEY,
            updated_at TEXT,
            payload_json TEXT NOT NULL
        )
        """
    )
    conn.commit()


def get_cursor(conn: sqlite3.Connection) -> str | None:
    row = conn.execute("SELECT value FROM sync_state WHERE key = 'events_cursor'").fetchone()
    return row[0] if row else None


def save_cursor(conn: sqlite3.Connection, cursor: str) -> None:
    conn.execute(
        "INSERT INTO sync_state (key, value) VALUES ('events_cursor', ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (cursor,),
    )


def upsert_events(conn: sqlite3.Connection, events: list[dict]) -> int:
    count = 0
    for ev in events:
        event_id = ev.get("id")
        if not event_id:
            continue
        conn.execute(
            "INSERT INTO events (id, updated_at, payload_json) VALUES (?, ?, ?) "
            "ON CONFLICT(id) DO UPDATE SET updated_at = excluded.updated_at, payload_json = excluded.payload_json",
            (str(event_id), ev.get("updatedAt") or ev.get("updated_at"), json.dumps(ev)),
        )
        count += 1
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description="Incremental cursor sync into SQLite.")
    parser.add_argument("--db", type=Path, default=Path("football_cache.sqlite"))
    parser.add_argument("--pages", type=int, default=3, help="Max cursor pages per run")
    parser.add_argument("--limit", type=int, default=100, help="Events per page")
    args = parser.parse_args()

    client = SportsDataClient()
    conn = sqlite3.connect(args.db)
    init_db(conn)
    cursor = get_cursor(conn)
    total = 0

    for page in range(1, args.pages + 1):
        params = {"limit": args.limit}
        if cursor:
            params["cursor"] = cursor
        payload = client.get("/v1/sync/events", params)
        items = payload.get("data") or payload.get("events") or []
        total += upsert_events(conn, items)
        next_cursor = payload.get("nextCursor") or (payload.get("pagination") or {}).get("nextCursor")
        if next_cursor:
            save_cursor(conn, str(next_cursor))
            cursor = str(next_cursor)
        conn.commit()
        print(f"Page {page}: upserted {len(items)} events (next_cursor={bool(next_cursor)})")
        if not next_cursor or not items:
            break

    print(f"Sync complete: {total} events upserted into {args.db}.")


if __name__ == "__main__":
    main()
