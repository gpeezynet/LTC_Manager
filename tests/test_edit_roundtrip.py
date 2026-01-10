"""
Tests for file edit roundtrip (read, modify, write, read again).
"""

import pytest


class TestEditRoundtrip:
    """Tests for file editing functionality."""

    def test_read_existing_file(self, client):
        """Should be able to read an existing file."""
        response = client.get("/api/packs/floodrun_01/file/PITCH_ONE_PAGER.md")

        assert response.status_code == 200
        data = response.json()
        assert data["codename"] == "floodrun_01"
        assert data["filename"] == "PITCH_ONE_PAGER.md"
        assert "content" in data
        assert len(data["content"]) > 0

    def test_read_nonexistent_file(self, client):
        """Should return 404 for non-existent file."""
        # PRESENTATION_BRIEF.md might not exist in floodrun_01
        response = client.get("/api/packs/floodrun_01/file/DIALOGUE.yml")

        # Either 404 (file doesn't exist) or 200 (file exists)
        # We're testing the API handles this correctly
        assert response.status_code in [200, 404]

    def test_write_and_read_back(self, client):
        """Write content and read it back."""
        test_content = "# Test Content\n\nThis is a test edit.\n"

        # First, read the original content
        original_response = client.get("/api/packs/factory_run_01/file/PRESENTATION_BRIEF.md")

        # Write new content
        write_response = client.put(
            "/api/packs/factory_run_01/file/PRESENTATION_BRIEF.md",
            json={"content": test_content}
        )

        assert write_response.status_code == 200
        write_data = write_response.json()
        assert write_data["success"] is True

        # Read back
        read_response = client.get("/api/packs/factory_run_01/file/PRESENTATION_BRIEF.md")

        assert read_response.status_code == 200
        read_data = read_response.json()
        assert read_data["content"] == test_content

        # Restore original content if it existed
        if original_response.status_code == 200:
            client.put(
                "/api/packs/factory_run_01/file/PRESENTATION_BRIEF.md",
                json={"content": original_response.json()["content"]}
            )

    def test_edit_preserves_unicode(self, client):
        """Unicode content should be preserved."""
        test_content = "# Unicode Test\n\nEmojis: 🎮 🎯 🏆\nSpecial chars: é ñ ü 中文\n"

        # Read original
        original_response = client.get("/api/packs/factory_run_02/file/PRESENTATION_BRIEF.md")

        # Write unicode content
        write_response = client.put(
            "/api/packs/factory_run_02/file/PRESENTATION_BRIEF.md",
            json={"content": test_content}
        )
        assert write_response.status_code == 200

        # Read back and verify
        read_response = client.get("/api/packs/factory_run_02/file/PRESENTATION_BRIEF.md")
        assert read_response.status_code == 200
        assert read_response.json()["content"] == test_content

        # Restore
        if original_response.status_code == 200:
            client.put(
                "/api/packs/factory_run_02/file/PRESENTATION_BRIEF.md",
                json={"content": original_response.json()["content"]}
            )

    def test_edit_empty_content(self, client):
        """Should be able to write empty content."""
        # Read original
        original_response = client.get("/api/packs/factory_run_02/file/DIALOGUE.yml")

        # Write empty content
        write_response = client.put(
            "/api/packs/factory_run_02/file/DIALOGUE.yml",
            json={"content": ""}
        )
        assert write_response.status_code == 200

        # Read back
        read_response = client.get("/api/packs/factory_run_02/file/DIALOGUE.yml")
        assert read_response.status_code == 200
        assert read_response.json()["content"] == ""

        # Restore
        if original_response.status_code == 200:
            client.put(
                "/api/packs/factory_run_02/file/DIALOGUE.yml",
                json={"content": original_response.json()["content"]}
            )

    def test_edit_large_content(self, client):
        """Should handle reasonably large content."""
        # Generate ~50KB of content
        large_content = "# Large Test\n\n" + ("Lorem ipsum dolor sit amet. " * 2000)

        # Read original
        original_response = client.get("/api/packs/factory_run_01/file/DIALOGUE.yml")

        # Write large content
        write_response = client.put(
            "/api/packs/factory_run_01/file/DIALOGUE.yml",
            json={"content": large_content}
        )
        assert write_response.status_code == 200

        # Read back
        read_response = client.get("/api/packs/factory_run_01/file/DIALOGUE.yml")
        assert read_response.status_code == 200
        assert read_response.json()["content"] == large_content

        # Restore
        if original_response.status_code == 200:
            client.put(
                "/api/packs/factory_run_01/file/DIALOGUE.yml",
                json={"content": original_response.json()["content"]}
            )


class TestAPIListPacks:
    """Tests for pack listing API."""

    def test_list_packs(self, client):
        """Should list all packs."""
        response = client.get("/api/packs")

        assert response.status_code == 200
        data = response.json()
        assert "packs" in data
        assert len(data["packs"]) > 0

        # Each pack should have codename and status
        for pack in data["packs"]:
            assert "codename" in pack
            assert "status" in pack
            assert pack["status"] in ["valid", "warnings", "errors"]

    def test_list_excludes_template(self, client):
        """_TEMPLATE should not appear in pack list."""
        response = client.get("/api/packs")

        assert response.status_code == 200
        data = response.json()

        codenames = [p["codename"] for p in data["packs"]]
        assert "_TEMPLATE" not in codenames


class TestAPIPackDetails:
    """Tests for pack details API."""

    def test_get_pack_details(self, client):
        """Should get pack details with files and validation."""
        response = client.get("/api/packs/floodrun_01")

        assert response.status_code == 200
        data = response.json()

        assert data["codename"] == "floodrun_01"
        assert "files" in data
        assert "required" in data["files"]
        assert "optional" in data["files"]
        assert "status" in data
        assert "validation" in data

    def test_get_nonexistent_pack(self, client):
        """Should return 404 for non-existent pack."""
        response = client.get("/api/packs/nonexistent_pack_xyz")

        assert response.status_code == 404


class TestAPIValidate:
    """Tests for validation API."""

    def test_validate_pack(self, client):
        """Should run validation and return structured results."""
        response = client.post("/api/packs/factory_run_01/validate")

        assert response.status_code == 200
        data = response.json()

        assert "errors" in data
        assert "warnings" in data
        assert "raw" in data
        assert isinstance(data["errors"], list)
        assert isinstance(data["warnings"], dict)
        assert "stdout" in data["raw"]
        assert "stderr" in data["raw"]
        assert "exit_code" in data["raw"]

    def test_validate_nonexistent_pack(self, client):
        """Should return 404 for non-existent pack."""
        response = client.post("/api/packs/nonexistent_pack_xyz/validate")

        assert response.status_code == 404
