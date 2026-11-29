# Sports Data Platform — Python & pandas Examples

[![OpenAPI 3.1](https://img.shields.io/badge/OpenAPI-3.1.0-0d7a5f)](https://sportsdataplatform.me/openapi.yaml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Practical Python & `pandas` examples for querying historical football league tables (1938/1946–2026), match statistics (4.9M+ records), closing odds archives (10.2M+ records) and incremental cursor sync through the [Sports Data Platform REST API](https://sportsdataplatform.me/en/football-data-api).

## Why this repository exists

Football analytics and quantitative backtesting pipelines routinely break on mismatched team names, timezone drift and static CSV scraping. Sports Data Platform exposes one canonical REST JSON model with OpenAPI 3.1:

- **Historical standings (`GET /v1/standings`)**: England (`E0`) back to 1938/39 and continuously from 1946/47 (81 seasons), Turkey (`T1`) from 1959 (65 seasons), Germany (`D1`) from 1963/64 (60 seasons), plus Spain (`SP1`), Italy (`I1`), France (`F1`), Portugal (`P1`), Netherlands (`N1`), Greece (`G1`) and Belgium (`B1`) from 1993–1995.
- **Modern match archive (`GET /v1/events`, `/v1/statistics`)**: 2M+ matches and 4.9M+ structured statistics (2000–2026) with explicit missing-value semantics (no silent zero-padding).
- **Closing & historical odds (`GET /v1/events/{id}/odds/archive`, `/odds/history`)**: 10.2M+ archived pre-closing and closing bookmaker observations tied to canonical event UUIDs.
- **Incremental ETL (`GET /v1/sync/events`)**: Cursor-based delta sync for scheduled workers and local SQLite/Postgres mirrors.

## Quick start (5 minutes)

1. Get a free Sandbox API key (`1,000` requests/month, `2` selected leagues, latest season, no credit card) at [sportsdataplatform.me/#pricing](https://sportsdataplatform.me/#pricing).
2. Install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Export your API key:

```bash
export SPORTS_DATA_API_KEY="sdp_live_or_sandbox_key_here"
```

4. Run any example:

```bash
# 1. Load historical Bundesliga (D1) or Premier League (E0) tables into pandas
python examples/01_standings_pandas.py --division D1 --season 1963

# 2. Compute Closing Line Value (CLV) & de-vigged implied probabilities from /odds/archive
python examples/02_closing_odds_clv.py --from-date 2025-08-01 --to-date 2025-09-01

# 3. Build a clean match-statistics feature table without zero-padding missing fields
python examples/03_match_stats_features.py --limit 25

# 4. Run incremental cursor sync into a local SQLite database
python examples/04_cursor_sync_sqlite.py --db football_cache.sqlite --pages 3
```

## Included examples

| Script | Endpoints used | What it demonstrates |
|---|---|---|
| `examples/01_standings_pandas.py` | `GET /v1/standings`, `GET /v1/standings/seasons` | Loading multi-decade league tables (`E0`, `D1`, `SP1`, `I1`, `F1`, `P1`) into a `pandas.DataFrame` and exporting CSV/Parquet |
| `examples/02_closing_odds_clv.py` | `GET /v1/events`, `GET /v1/events/{id}/odds/archive`, `/odds/history` | Removing bookmaker overround, comparing opening vs closing lines and computing CLV |
| `examples/03_match_stats_features.py` | `GET /v1/statistics`, `GET /v1/events/{id}/statistics` | Joining match stats onto canonical event IDs while preserving `NaN` for unavailable historical metrics |
| `examples/04_cursor_sync_sqlite.py` | `GET /v1/sync/events` | Persisting sync cursors in SQLite so recurring ETL jobs pull only changed fixtures and scores |
| `examples/client.py` | Shared thin `requests` wrapper | Retry/backoff, `x-api-key` auth, typed error reporting and OpenAPI base URL |

## Documentation & Guides

- Interactive API docs: https://sportsdataplatform.me/docs
- OpenAPI 3.1 YAML: https://sportsdataplatform.me/openapi.yaml
- OpenAPI 3.1 JSON: https://api.sportsdataplatform.me/openapi.json
- [Python Football Data API Quickstart](https://sportsdataplatform.me/en/python-football-data-api-quickstart)
- [Football Backtesting Dataset API](https://sportsdataplatform.me/en/football-backtesting-dataset-api)
- [Closing Odds Football API](https://sportsdataplatform.me/en/closing-odds-football-api)
- [Historical Football Standings API (1938–2026)](https://sportsdataplatform.me/en/historical-football-standings-api)

## Running local tests (no API key required)

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
