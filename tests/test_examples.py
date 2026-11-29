"""Offline unit tests for Sports Data Platform Python examples (no API key required)."""

from __future__ import annotations

import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "examples"))

from client import SportsDataClient  # noqa: E402
from importlib import import_module  # noqa: E402

clv_mod = import_module("02_closing_odds_clv")
sync_mod = import_module("04_cursor_sync_sqlite")


class TestExamples(unittest.TestCase):
    def test_client_requires_api_key(self) -> None:
        with self.assertRaises(ValueError):
            SportsDataClient(api_key="")

    def test_remove_overround_sums_to_one(self) -> None:
        probs = clv_mod.remove_overround([2.0, 3.5, 4.0])
        self.assertAlmostEqual(sum(probs), 1.0, places=9)
        self.assertGreater(probs[0], probs[1])
        self.assertGreater(probs[1], probs[2])

    def test_compute_clv_positive_and_negative(self) -> None:
        self.assertAlmostEqual(clv_mod.compute_clv(2.20, 0.50), 0.10, places=6)
        self.assertAlmostEqual(clv_mod.compute_clv(1.90, 0.50), -0.05, places=6)

    def test_sqlite_cursor_sync_upsert(self) -> None:
        conn = sqlite3.connect(":memory:")
        sync_mod.init_db(conn)
        self.assertIsNone(sync_mod.get_cursor(conn))
        n = sync_mod.upsert_events(conn, [{"id": "evt-1", "updatedAt": "2026-11-29T12:00:00Z"}])
        self.assertEqual(n, 1)
        sync_mod.save_cursor(conn, "cur_abc123")
        conn.commit()
        self.assertEqual(sync_mod.get_cursor(conn), "cur_abc123")


if __name__ == "__main__":
    unittest.main()
