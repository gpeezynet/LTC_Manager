"""
SQLite-based history tracking for pitch pack scores.

Stores scoring history to enable:
- Viewing score improvement over time
- Comparing scores across packs
- Tracking which commit achieved which score
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

from .config import ensure_data_dir, get_history_db_path
from .types import HistoryEntry, ScoringReport, ScoreCategory


# =============================================================================
# Database Schema
# =============================================================================

SCHEMA = """
CREATE TABLE IF NOT EXISTS score_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pack_path TEXT NOT NULL,
    pack_name TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    score INTEGER NOT NULL,
    breakdown TEXT NOT NULL,
    git_commit TEXT,
    passed INTEGER NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_pack_path ON score_history(pack_path);
CREATE INDEX IF NOT EXISTS idx_pack_name ON score_history(pack_name);
CREATE INDEX IF NOT EXISTS idx_timestamp ON score_history(timestamp);
"""


# =============================================================================
# Database Connection
# =============================================================================

class HistoryDB:
    """SQLite database for score history."""

    def __init__(self, db_path: Optional[Path] = None):
        """
        Initialize the history database.

        Args:
            db_path: Path to the database file. Defaults to ~/.slicefoundry/history.db
        """
        if db_path is None:
            ensure_data_dir()
            db_path = get_history_db_path()

        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        """Initialize the database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.executescript(SCHEMA)

    def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection with row factory."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    # =========================================================================
    # Write Operations
    # =========================================================================

    def record_score(self, report: ScoringReport) -> int:
        """
        Record a scoring result in the history.

        Args:
            report: The scoring report to record

        Returns:
            The ID of the inserted record
        """
        breakdown = {
            cat.value: score.score
            for cat, score in report.breakdown.items()
        }

        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO score_history
                    (pack_path, pack_name, timestamp, score, breakdown, git_commit, passed)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    report.pack_path,
                    report.pack_name,
                    report.timestamp.isoformat(),
                    report.total_score,
                    json.dumps(breakdown),
                    report.git_commit,
                    1 if report.passed else 0,
                ),
            )
            return cursor.lastrowid

    def record_entry(self, entry: HistoryEntry) -> int:
        """
        Record a history entry directly.

        Args:
            entry: The history entry to record

        Returns:
            The ID of the inserted record
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO score_history
                    (pack_path, pack_name, timestamp, score, breakdown, git_commit, passed)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    entry.pack_path,
                    entry.pack_name,
                    entry.timestamp.isoformat(),
                    entry.score,
                    json.dumps(entry.breakdown),
                    entry.git_commit,
                    1 if entry.passed else 0,
                ),
            )
            return cursor.lastrowid

    # =========================================================================
    # Read Operations
    # =========================================================================

    def get_history(
        self,
        pack_path: Optional[str] = None,
        pack_name: Optional[str] = None,
        limit: int = 50,
    ) -> list[HistoryEntry]:
        """
        Get scoring history, optionally filtered by pack.

        Args:
            pack_path: Filter by exact pack path
            pack_name: Filter by pack name (can match multiple paths)
            limit: Maximum number of entries to return

        Returns:
            List of history entries, most recent first
        """
        query = "SELECT * FROM score_history"
        params = []

        if pack_path:
            query += " WHERE pack_path = ?"
            params.append(pack_path)
        elif pack_name:
            query += " WHERE pack_name = ?"
            params.append(pack_name)

        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)

        with self._get_connection() as conn:
            rows = conn.execute(query, params).fetchall()

        return [self._row_to_entry(row) for row in rows]

    def get_latest(self, pack_path: str) -> Optional[HistoryEntry]:
        """
        Get the most recent score for a pack.

        Args:
            pack_path: Path to the pack

        Returns:
            The most recent history entry or None
        """
        with self._get_connection() as conn:
            row = conn.execute(
                """
                SELECT * FROM score_history
                WHERE pack_path = ?
                ORDER BY timestamp DESC
                LIMIT 1
                """,
                (pack_path,),
            ).fetchone()

        if row:
            return self._row_to_entry(row)
        return None

    def get_score_trend(
        self, pack_path: str, limit: int = 10
    ) -> list[tuple[datetime, int]]:
        """
        Get score trend over time for a pack.

        Args:
            pack_path: Path to the pack
            limit: Maximum number of points

        Returns:
            List of (timestamp, score) tuples, oldest first
        """
        with self._get_connection() as conn:
            rows = conn.execute(
                """
                SELECT timestamp, score FROM score_history
                WHERE pack_path = ?
                ORDER BY timestamp DESC
                LIMIT ?
                """,
                (pack_path, limit),
            ).fetchall()

        # Reverse to get oldest first (for plotting)
        return [
            (datetime.fromisoformat(row["timestamp"]), row["score"])
            for row in reversed(rows)
        ]

    def get_all_packs(self) -> list[dict]:
        """
        Get summary of all packs in history.

        Returns:
            List of dicts with pack_name, pack_path, latest_score, entry_count
        """
        with self._get_connection() as conn:
            rows = conn.execute(
                """
                SELECT
                    pack_name,
                    pack_path,
                    MAX(timestamp) as latest_timestamp,
                    COUNT(*) as entry_count
                FROM score_history
                GROUP BY pack_path
                ORDER BY latest_timestamp DESC
                """
            ).fetchall()

        results = []
        for row in rows:
            # Get the latest score for this pack
            latest = self.get_latest(row["pack_path"])
            results.append({
                "pack_name": row["pack_name"],
                "pack_path": row["pack_path"],
                "latest_score": latest.score if latest else 0,
                "latest_passed": latest.passed if latest else False,
                "entry_count": row["entry_count"],
                "latest_timestamp": row["latest_timestamp"],
            })

        return results

    def compare_to_previous(self, report: ScoringReport) -> Optional[dict]:
        """
        Compare a new report to the previous score.

        Args:
            report: The new scoring report

        Returns:
            Dict with delta info or None if no previous score
        """
        previous = self.get_latest(report.pack_path)
        if not previous:
            return None

        delta = report.total_score - previous.score
        breakdown_delta = {}

        for cat, score in report.breakdown.items():
            prev_score = previous.breakdown.get(cat.value, 0)
            breakdown_delta[cat.value] = score.score - prev_score

        return {
            "previous_score": previous.score,
            "current_score": report.total_score,
            "delta": delta,
            "improved": delta > 0,
            "breakdown_delta": breakdown_delta,
            "previous_timestamp": previous.timestamp,
            "previous_commit": previous.git_commit,
        }

    # =========================================================================
    # Utility Methods
    # =========================================================================

    def _row_to_entry(self, row: sqlite3.Row) -> HistoryEntry:
        """Convert a database row to a HistoryEntry."""
        return HistoryEntry(
            id=row["id"],
            pack_path=row["pack_path"],
            pack_name=row["pack_name"],
            timestamp=datetime.fromisoformat(row["timestamp"]),
            score=row["score"],
            breakdown=json.loads(row["breakdown"]),
            git_commit=row["git_commit"],
            passed=bool(row["passed"]),
        )

    def clear_history(self, pack_path: Optional[str] = None) -> int:
        """
        Clear history, optionally for a specific pack.

        Args:
            pack_path: If provided, only clear history for this pack

        Returns:
            Number of entries deleted
        """
        with self._get_connection() as conn:
            if pack_path:
                cursor = conn.execute(
                    "DELETE FROM score_history WHERE pack_path = ?",
                    (pack_path,),
                )
            else:
                cursor = conn.execute("DELETE FROM score_history")
            return cursor.rowcount

    def get_statistics(self) -> dict:
        """
        Get overall statistics from the history.

        Returns:
            Dict with total_entries, unique_packs, avg_score, etc.
        """
        with self._get_connection() as conn:
            row = conn.execute(
                """
                SELECT
                    COUNT(*) as total_entries,
                    COUNT(DISTINCT pack_path) as unique_packs,
                    AVG(score) as avg_score,
                    MAX(score) as max_score,
                    MIN(score) as min_score,
                    SUM(CASE WHEN passed = 1 THEN 1 ELSE 0 END) as passed_count
                FROM score_history
                """
            ).fetchone()

        return {
            "total_entries": row["total_entries"],
            "unique_packs": row["unique_packs"],
            "avg_score": round(row["avg_score"], 1) if row["avg_score"] else 0,
            "max_score": row["max_score"] or 0,
            "min_score": row["min_score"] or 0,
            "passed_count": row["passed_count"],
            "pass_rate": (
                round(row["passed_count"] / row["total_entries"] * 100, 1)
                if row["total_entries"] > 0
                else 0
            ),
        }


# =============================================================================
# Module-level convenience functions
# =============================================================================

_db: Optional[HistoryDB] = None


def get_history_db() -> HistoryDB:
    """Get the singleton history database instance."""
    global _db
    if _db is None:
        _db = HistoryDB()
    return _db


def record_score(report: ScoringReport) -> int:
    """Record a scoring result in the history."""
    return get_history_db().record_score(report)


def get_history(
    pack_path: Optional[str] = None,
    pack_name: Optional[str] = None,
    limit: int = 50,
) -> list[HistoryEntry]:
    """Get scoring history."""
    return get_history_db().get_history(pack_path, pack_name, limit)


def get_latest(pack_path: str) -> Optional[HistoryEntry]:
    """Get the most recent score for a pack."""
    return get_history_db().get_latest(pack_path)
