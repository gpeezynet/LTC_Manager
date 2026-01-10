"""
Tests for new studio features: scoring, render, export, and pack creation.
"""

import pytest
import shutil
from pathlib import Path

from studio.services.packs import (
    create_pack,
    is_valid_new_codename,
    get_pitches_dir,
    InvalidCodenameError,
    PackExistsError,
)
from studio.services.tools import parse_score, run_score
from studio.services.exports import (
    is_safe_export_path,
    safe_resolve_export,
    get_exports_dir,
)
from studio.services.packs import PathTraversalError


class TestScoreEndpoint:
    """Tests for the score endpoint."""

    def test_score_endpoint_success_or_null(self, client):
        """Score endpoint should return JSON with score (int or null) and raw output."""
        response = client.post("/api/packs/floodrun_01/score")
        assert response.status_code == 200

        data = response.json()
        assert "score" in data
        assert "raw" in data
        assert isinstance(data["raw"], dict)
        assert "stdout" in data["raw"]
        assert "stderr" in data["raw"]
        assert "exit_code" in data["raw"]

        # Score should be int or None
        if data["score"] is not None:
            assert isinstance(data["score"], int)
            assert 0 <= data["score"] <= 100

    def test_score_endpoint_invalid_pack(self, client):
        """Score endpoint should return 404 for non-existent pack."""
        response = client.post("/api/packs/nonexistent_pack_xyz/score")
        assert response.status_code == 404

    def test_score_endpoint_traversal_blocked(self, client):
        """Score endpoint should block path traversal."""
        response = client.post("/api/packs/../etc/score")
        assert response.status_code in [400, 404]


class TestParseScore:
    """Tests for score parsing."""

    def test_parse_total_score(self):
        """Parse TOTAL: XX/100 format."""
        stdout = "TOTAL: 88/100 (threshold: 70) [PASS]"
        assert parse_score(stdout) == 88

    def test_parse_score_zero(self):
        """Parse score of 0."""
        stdout = "TOTAL: 0/100 [FAIL]"
        assert parse_score(stdout) == 0

    def test_parse_score_100(self):
        """Parse perfect score."""
        stdout = "TOTAL: 100/100 [PASS]"
        assert parse_score(stdout) == 100

    def test_parse_no_score(self):
        """Return None when no score found."""
        stdout = "Some other output without a score"
        assert parse_score(stdout) is None

    def test_parse_invalid_score(self):
        """Return None for scores outside 0-100."""
        stdout = "TOTAL: 150/100"
        assert parse_score(stdout) is None


class TestExportsRoute:
    """Tests for exports file serving route."""

    def test_exports_route_blocks_traversal(self, client):
        """Exports route should block path traversal attempts."""
        # Various traversal attempts
        traversal_paths = [
            "../../../etc/passwd",
            "..%2f..%2f..%2fetc/passwd",
            "pack/../../../etc/passwd",
            "\\..\\..\\etc\\passwd",
        ]

        for path in traversal_paths:
            response = client.get(f"/exports/{path}")
            assert response.status_code in [400, 404], f"Path {path} should be blocked"

    def test_exports_route_404_for_missing_file(self, client):
        """Exports route should return 404 for non-existent files."""
        response = client.get("/exports/nonexistent_pack/nonexistent_file.html")
        assert response.status_code == 404


class TestExportsPathSafety:
    """Tests for export path safety functions."""

    def test_safe_export_path_valid(self):
        """Valid paths should pass."""
        assert is_safe_export_path("pack_name/file.html") is True
        assert is_safe_export_path("pack/subdir/file.txt") is True

    def test_safe_export_path_traversal(self):
        """Traversal attempts should be blocked."""
        assert is_safe_export_path("../etc/passwd") is False
        assert is_safe_export_path("pack/../../../etc") is False
        assert is_safe_export_path("..") is False

    def test_safe_export_path_absolute(self):
        """Absolute paths should be blocked."""
        assert is_safe_export_path("/etc/passwd") is False
        assert is_safe_export_path("\\Windows\\System32") is False

    def test_safe_export_path_url_encoded(self):
        """URL-encoded paths should be blocked."""
        assert is_safe_export_path("..%2f..%2fetc") is False

    def test_safe_export_path_null_byte(self):
        """Null bytes should be blocked."""
        assert is_safe_export_path("file\x00.txt") is False


class TestCreatePack:
    """Tests for pack creation."""

    @pytest.fixture(autouse=True)
    def cleanup_test_packs(self):
        """Clean up any test packs after each test."""
        yield
        # Cleanup
        pitches_dir = get_pitches_dir()
        test_packs = ["test_new_pack", "another_test_pack"]
        for pack_name in test_packs:
            pack_path = pitches_dir / pack_name
            if pack_path.exists():
                shutil.rmtree(pack_path)

    def test_create_pack_copies_template_and_blocks_bad_names(self, client):
        """Create pack should copy template and reject invalid names."""
        # Test invalid names are rejected
        invalid_names = [
            "UPPERCASE",
            "has-hyphen",
            "has space",
            "../traversal",
            "123starts_with_number",
            "",
            "a",  # Too short
        ]

        for name in invalid_names:
            response = client.post("/api/packs", json={"codename": name})
            assert response.status_code == 400, f"Name '{name}' should be rejected"

        # Test valid creation
        response = client.post("/api/packs", json={
            "codename": "test_new_pack",
            "title": "Test Game"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["codename"] == "test_new_pack"

        # Verify files were copied
        pack_path = get_pitches_dir() / "test_new_pack"
        assert pack_path.is_dir()
        assert (pack_path / "PITCH_ONE_PAGER.md").is_file()
        assert (pack_path / "SLICE_SPEC.md").is_file()

        # Verify title was substituted
        content = (pack_path / "PITCH_ONE_PAGER.md").read_text()
        assert "Test Game" in content

    def test_create_pack_rejects_existing(self, client):
        """Create pack should reject existing pack names."""
        # First creation should succeed
        response = client.post("/api/packs", json={"codename": "test_new_pack"})
        assert response.status_code == 200

        # Second creation should fail with 409
        response = client.post("/api/packs", json={"codename": "test_new_pack"})
        assert response.status_code == 409


class TestValidNewCodename:
    """Tests for codename validation."""

    def test_valid_codenames(self):
        """Valid codenames should pass."""
        assert is_valid_new_codename("my_game") is True
        assert is_valid_new_codename("game_01") is True
        assert is_valid_new_codename("ab") is True

    def test_invalid_codenames(self):
        """Invalid codenames should fail."""
        assert is_valid_new_codename("") is False
        assert is_valid_new_codename("a") is False  # Too short
        assert is_valid_new_codename("MyGame") is False  # Uppercase
        assert is_valid_new_codename("my-game") is False  # Hyphen
        assert is_valid_new_codename("123game") is False  # Starts with number
        assert is_valid_new_codename("my game") is False  # Space
        assert is_valid_new_codename("../etc") is False  # Traversal


class TestRenderAndExportEndpoints:
    """Tests for render and export endpoints."""

    def test_render_and_export_endpoints_return_raw_even_on_failure(self, client):
        """Render and export endpoints should return raw output even on failure."""
        # Test render endpoint
        response = client.post("/api/packs/floodrun_01/render")
        assert response.status_code == 200
        data = response.json()
        assert "outputs" in data
        assert "raw" in data
        assert isinstance(data["raw"], dict)
        assert "stdout" in data["raw"]
        assert "stderr" in data["raw"]
        assert "exit_code" in data["raw"]

        # Test export endpoint
        response = client.post("/api/packs/floodrun_01/export_notebooklm")
        assert response.status_code == 200
        data = response.json()
        assert "outputs" in data
        assert "raw" in data
        assert isinstance(data["raw"], dict)
        assert "stdout" in data["raw"]
        assert "stderr" in data["raw"]
        assert "exit_code" in data["raw"]

    def test_render_invalid_pack(self, client):
        """Render endpoint should return 404 for non-existent pack."""
        response = client.post("/api/packs/nonexistent_xyz/render")
        assert response.status_code == 404

    def test_export_invalid_pack(self, client):
        """Export endpoint should return 404 for non-existent pack."""
        response = client.post("/api/packs/nonexistent_xyz/export_notebooklm")
        assert response.status_code == 404

    def test_render_traversal_blocked(self, client):
        """Render endpoint should block path traversal."""
        response = client.post("/api/packs/../etc/render")
        assert response.status_code in [400, 404]

    def test_export_traversal_blocked(self, client):
        """Export endpoint should block path traversal."""
        response = client.post("/api/packs/../etc/export_notebooklm")
        assert response.status_code in [400, 404]


class TestRenderOutputFiles:
    """Tests for render output file discovery."""

    def test_render_creates_outputs(self, client):
        """Render should create output files and return paths."""
        response = client.post("/api/packs/floodrun_01/render")
        assert response.status_code == 200
        data = response.json()

        # Should have at least HTML output
        if data["raw"]["exit_code"] == 0:
            html_outputs = [o for o in data["outputs"] if o["type"] == "html"]
            assert len(html_outputs) >= 1

            # Verify the file is accessible
            for output in html_outputs:
                file_response = client.get(f"/{output['path']}")
                assert file_response.status_code == 200
