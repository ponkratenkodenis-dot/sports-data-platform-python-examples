"""Example 3: Pull structured match statistics while keeping missing values explicit (NaN)."""

from __future__ import annotations

import argparse

import pandas as pd

from client import SportsDataClient


def normalize_stats_rows(rows: list[dict]) -> pd.DataFrame:
    """Convert raw /v1/statistics items to a DataFrame without zero-filling missing metrics."""
    df = pd.json_normalize(rows)
    return df


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch paginated football match statistics.")
    parser.add_argument("--competition-id", default=None, help="Canonical competition UUID")
    parser.add_argument("--from-date", default=None, help="Start date YYYY-MM-DD")
    parser.add_argument("--limit", type=int, default=25, help="Rows per page")
    args = parser.parse_args()

    client = SportsDataClient()
    payload = client.get(
        "/v1/statistics",
        {"competitionId": args.competition_id, "from": args.from_date, "limit": args.limit},
    )
    rows = payload.get("data") or payload.get("items") or []
    df = normalize_stats_rows(rows)
    print(f"Loaded {len(df)} match statistics rows ({len(df.columns)} columns).")
    if not df.empty:
        print(df.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
