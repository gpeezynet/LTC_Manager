"""
Tests for history tracking functionality including the --clear option.
"""

import pytest
import tempfile
from datetime import datetime
from pathlib import Path

from slicefoundry.history import HistoryDB
from slicefoundry.types import HistoryEntry


@pytest.fixture
def temp_db():
    """Create a temporary database for testing."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = Path(f.name)

    db = HistoryDB(db_path)
    yield db

    # Cleanup
    db_path.unlink(missing_ok=True)


@pytest.fixture
def populated_db(temp_db):
    """Create a database with some test entries."""
    entries = [
        HistoryEntry(
            id=None,
            pack_path="/path/to/pack1",
            pack_name="pack1",
            timestamp=datetime(2024, 1, 1, 10, 0, 0),
            score=75,
            breakdown={"clarity": 20, "completeness": 15},
            git_commit="abc123",
            passed=True,
        ),
        HistoryEntry(
            id=None,
            pack_path="/path/to/pack1",
            pack_name="pack1",
            timestamp=datetime(2024, 1, 2, 10, 0, 0),
            score=80,
            breakdown={"clarity": 22, "completeness": 18},
            git_commit="def456",
            passed=True,
        ),
        HistoryEntry(
            id=None,
            pack_path="/path/to/pack2",
            pack_name="pack2",
            timestamp=datetime(2024, 1, 1, 12, 0, 0),
            score=60,
            breakdown={"clarity": 15, "completeness": 12},
            git_commit="ghi789",
            passed=False,
        ),
    ]

    for entry in entries:
        temp_db.record_entry(entry)

    return temp_db


class TestHistoryDBClear:
    """Tests for the clear_history functionality."""

    def test_clear_all_history(self, populated_db):
        """Clearing all history should remove all entries."""
        # Verify we have entries
        assert len(populated_db.get_history()) == 3

        # Clear all history
        deleted = populated_db.clear_history()

        assert deleted == 3
        assert len(populated_db.get_history()) == 0

    def test_clear_specific_pack_history(self, populated_db):
        """Clearing history for a specific pack should only remove that pack's entries."""
        # Verify initial state
        assert len(populated_db.get_history()) == 3

        # Clear only pack1 history
        deleted = populated_db.clear_history(pack_path="/path/to/pack1")

        assert deleted == 2

        # Check remaining entries
        remaining = populated_db.get_history()
        assert len(remaining) == 1
        assert remaining[0].pack_name == "pack2"

    def test_clear_nonexistent_pack(self, populated_db):
        """Clearing history for a non-existent pack should return 0."""
        deleted = populated_db.clear_history(pack_path="/nonexistent/pack")
        assert deleted == 0

        # Original entries should remain
        assert len(populated_db.get_history()) == 3

    def test_clear_empty_database(self, temp_db):
        """Clearing an empty database should return 0."""
        deleted = temp_db.clear_history()
        assert deleted == 0


class TestHistoryDBStatistics:
    """Tests for history statistics including min/max scores."""

    def test_statistics_include_min_max(self, populated_db):
        """Statistics should include min_score and max_score."""
        stats = populated_db.get_statistics()

        assert "min_score" in stats
        assert "max_score" in stats
        assert stats["min_score"] == 60
        assert stats["max_score"] == 80

    def test_statistics_empty_database(self, temp_db):
        """Statistics for empty database should have sensible defaults."""
        stats = temp_db.get_statistics()

        assert stats["total_entries"] == 0
        assert stats["min_score"] == 0
        assert stats["max_score"] == 0
        assert stats["avg_score"] == 0

    def test_statistics_pass_rate(self, populated_db):
        """Pass rate should be correctly calculated."""
        stats = populated_db.get_statistics()

        # 2 passed out of 3 = 66.7%
        assert stats["passed_count"] == 2
        assert stats["pass_rate"] == pytest.approx(66.7, rel=0.1)
