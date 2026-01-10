"""
Tests for path traversal protection and safe file handling.
"""

import pytest

from studio.services.packs import (
    is_safe_codename,
    is_safe_filename,
    safe_resolve_pack,
    safe_resolve_file,
    PathTraversalError,
    InvalidFilenameError,
    PackNotFoundError,
    ALLOWED_FILES,
)


class TestSafeCodename:
    """Tests for is_safe_codename function."""

    def test_valid_codename(self):
        """Valid codenames should pass."""
        assert is_safe_codename("my_pack") is True
        assert is_safe_codename("pack-name") is True
        assert is_safe_codename("pack123") is True
        assert is_safe_codename("MyPack") is True

    def test_empty_codename(self):
        """Empty codename should fail."""
        assert is_safe_codename("") is False

    def test_path_traversal_dots(self):
        """Double dots should be blocked."""
        assert is_safe_codename("..") is False
        assert is_safe_codename("../etc") is False
        assert is_safe_codename("pack/../other") is False
        assert is_safe_codename("pack/..") is False

    def test_path_traversal_slashes(self):
        """Slashes should be blocked."""
        assert is_safe_codename("pack/subdir") is False
        assert is_safe_codename("/etc/passwd") is False
        assert is_safe_codename("pack\\subdir") is False
        assert is_safe_codename("C:\\Windows") is False

    def test_url_encoded_traversal(self):
        """URL-encoded characters should be blocked."""
        assert is_safe_codename("..%2f..") is False
        assert is_safe_codename("pack%00") is False
        assert is_safe_codename("%2e%2e") is False

    def test_null_byte(self):
        """Null bytes should be blocked."""
        assert is_safe_codename("pack\x00.md") is False

    def test_template_blocked(self):
        """_TEMPLATE should be blocked from editing."""
        assert is_safe_codename("_TEMPLATE") is False

    def test_special_characters(self):
        """Special characters should be blocked."""
        assert is_safe_codename("pack name") is False
        assert is_safe_codename("pack@name") is False
        assert is_safe_codename("pack!name") is False
        assert is_safe_codename("pack$name") is False


class TestSafeFilename:
    """Tests for is_safe_filename function."""

    def test_required_files_allowed(self):
        """Required files should be allowed."""
        assert is_safe_filename("PITCH_ONE_PAGER.md") is True
        assert is_safe_filename("SLICE_SPEC.md") is True
        assert is_safe_filename("ACT1_LEVEL_GRAPH.md") is True
        assert is_safe_filename("PLAYTEST_SCRIPT.md") is True
        assert is_safe_filename("BUILD_TICKETS.md") is True

    def test_optional_files_allowed(self):
        """Optional files should be allowed."""
        assert is_safe_filename("PRESENTATION_BRIEF.md") is True
        assert is_safe_filename("ASSET_MANIFEST.yml") is True
        assert is_safe_filename("DIALOGUE.yml") is True

    def test_arbitrary_files_blocked(self):
        """Arbitrary filenames should be blocked."""
        assert is_safe_filename("README.md") is False
        assert is_safe_filename("config.yml") is False
        assert is_safe_filename("script.py") is False
        assert is_safe_filename(".env") is False

    def test_traversal_attempts_blocked(self):
        """Path traversal in filename should be blocked."""
        assert is_safe_filename("../../../etc/passwd") is False
        assert is_safe_filename("..\\..\\windows\\system32") is False
        assert is_safe_filename("PITCH_ONE_PAGER.md/../../../secret") is False


class TestSafeResolvePack:
    """Tests for safe_resolve_pack function."""

    def test_valid_pack(self):
        """Valid existing pack should resolve successfully."""
        # This assumes floodrun_01 exists from the fixture data
        path = safe_resolve_pack("floodrun_01")
        assert path.is_dir()
        assert path.name == "floodrun_01"

    def test_traversal_attempt_raises(self):
        """Path traversal should raise PathTraversalError."""
        with pytest.raises(PathTraversalError):
            safe_resolve_pack("../etc")

        with pytest.raises(PathTraversalError):
            safe_resolve_pack("pack/../../../etc")

    def test_nonexistent_pack_raises(self):
        """Non-existent pack should raise PackNotFoundError."""
        with pytest.raises(PackNotFoundError):
            safe_resolve_pack("nonexistent_pack_xyz")


class TestSafeResolveFile:
    """Tests for safe_resolve_file function."""

    def test_valid_file(self):
        """Valid file in valid pack should resolve."""
        # This assumes floodrun_01/PITCH_ONE_PAGER.md exists
        path = safe_resolve_file("floodrun_01", "PITCH_ONE_PAGER.md")
        assert path.name == "PITCH_ONE_PAGER.md"

    def test_invalid_filename_raises(self):
        """Invalid filename should raise InvalidFilenameError."""
        with pytest.raises(InvalidFilenameError):
            safe_resolve_file("floodrun_01", "README.md")

        with pytest.raises(InvalidFilenameError):
            safe_resolve_file("floodrun_01", "secret.txt")

    def test_traversal_in_codename_raises(self):
        """Path traversal in codename should raise."""
        with pytest.raises(PathTraversalError):
            safe_resolve_file("../etc", "PITCH_ONE_PAGER.md")


class TestAPIPathTraversal:
    """Test path traversal protection at API level."""

    def test_get_pack_traversal(self, client):
        """GET /api/packs/{codename} should block traversal."""
        # Both 400 (bad request) and 404 (not found) are valid blocking responses
        response = client.get("/api/packs/../etc")
        assert response.status_code in [400, 404]

        response = client.get("/api/packs/..%2f..%2fetc")
        assert response.status_code in [400, 404]

    def test_get_file_invalid_filename(self, client):
        """GET file should reject invalid filenames."""
        response = client.get("/api/packs/floodrun_01/file/README.md")
        assert response.status_code == 400

        # Path traversal in filename - router may parse differently
        response = client.get("/api/packs/floodrun_01/file/../../../etc/passwd")
        assert response.status_code in [400, 404]

    def test_put_file_traversal(self, client):
        """PUT file should block traversal attempts."""
        response = client.put(
            "/api/packs/../etc/file/PITCH_ONE_PAGER.md",
            json={"content": "malicious content"}
        )
        # Both 400 and 404 are valid blocking responses
        assert response.status_code in [400, 404]

    def test_put_file_invalid_filename(self, client):
        """PUT file should reject invalid filenames."""
        response = client.put(
            "/api/packs/floodrun_01/file/evil.py",
            json={"content": "import os; os.system('rm -rf /')"}
        )
        assert response.status_code == 400

    def test_validate_traversal(self, client):
        """POST validate should block traversal."""
        response = client.post("/api/packs/../../../etc/validate")
        # Both 400 and 404 are valid blocking responses
        assert response.status_code in [400, 404]
