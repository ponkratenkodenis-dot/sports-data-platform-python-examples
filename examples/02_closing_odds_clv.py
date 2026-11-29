"""Example 2: Compute implied probabilities, overround removal, and CLV from /odds/archive."""

from __future__ import annotations

import argparse
from typing import Iterable

import pandas as pd

from client import SportsDataClient


def remove_overround(decimal_odds: Iterable[float]) -> list[float]:
    """Convert decimal bookmaker odds (e.g. 1X2) into normalized fair probabilities."""
    odds = [float(o) for o in decimal_odds]
    if not odds or any(o <= 1.0 for o in odds):
        raise ValueError("All decimal odds must be strictly greater than 1.0")
    raw = [1.0 / o for o in odds]
    overround = sum(raw)
    return [p / overround for p in raw]


def compute_clv(bet_odds: float, closing_fair_prob: float) -> float:
    """Expected value edge (CLV) relative to the de-vigged closing probability."""
    if bet_odds <= 1.0 or not (0.0 < closing_fair_prob < 1.0):
        raise ValueError("Invalid bet_odds or closing_fair_prob")
    return (bet_odds * closing_fair_prob) - 1.0


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch archived closing odds and compute CLV.")
    parser.add_argument("--from-date", default="2025-08-01", help="Start date YYYY-MM-DD (UTC)")
    parser.add_argument("--to-date", default="2025-09-01", help="End date YYYY-MM-DD (UTC)")
    parser.add_argument("--limit", type=int, default=10, help="Number of events to inspect")
    args = parser.parse_args()

    client = SportsDataClient()
    events_payload = client.get("/v1/events", {"from": args.from_date, "to": args.to_date, "limit": args.limit})
    events = events_payload.get("data") or events_payload.get("events") or []
    records = []
    for ev in events:
        event_id = ev.get("id")
        if not event_id:
            continue
        archive = client.get(f"/v1/events/{event_id}/odds/archive", {"snapshot": "closing", "limit": 50})
        rows = archive.get("data") or archive.get("odds") or []
        for row in rows:
            records.append({"event_id": event_id, **row})
    df = pd.json_normalize(records)
    print(f"Fetched {len(df)} closing odds rows across {len(events)} events.")
    if not df.empty:
        print(df.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
