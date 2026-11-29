"""Example 1: Load historical football league standings into pandas."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from client import SportsDataClient


def fetch_standings_df(client: SportsDataClient, division: str, season: str) -> pd.DataFrame:
    payload = client.get("/v1/standings", {"division": division, "season": season})
    rows = payload.get("rows") or payload.get("data") or []
    return pd.json_normalize(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch historical league standings into pandas.")
    parser.add_argument("--division", default="D1", help="Division code: E0, D1, SP1, I1, F1, P1, T1, N1...")
    parser.add_argument("--season", default="1963", help="Season start year, e.g. 1946, 1963, 2024")
    parser.add_argument("--csv", type=Path, default=None, help="Optional CSV output path")
    args = parser.parse_args()

    client = SportsDataClient()
    df = fetch_standings_df(client, args.division, args.season)
    preferred = [c for c in ("position", "team.name", "played", "won", "drawn", "lost", "goalsFor", "goalsAgainst", "points") if c in df.columns]
    print(df[preferred].to_string(index=False) if preferred else df.head(20).to_string(index=False))
    if args.csv:
        df.to_csv(args.csv, index=False)
        print(f"\nSaved {len(df)} rows to {args.csv}")


if __name__ == "__main__":
    main()
