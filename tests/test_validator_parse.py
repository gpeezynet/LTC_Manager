"""
Tests for validator output parsing.
"""

import pytest

from studio.services.runner import RunResult
from studio.services.parse_validator import (
    parse_validator_output,
    get_pack_status,
    ParsedResult,
)


class TestParseValidatorOutput:
    """Tests for parse_validator_output function."""

    def test_parse_todo_warning(self):
        """Parse TODO warnings correctly."""
        result = RunResult(
            stdout="WARN: TODO found in docs/pitches/test/SLICE_SPEC.md\n",
            stderr="",
            exit_code=0,
        )

        parsed = parse_validator_output(result)

        assert len(parsed.warnings["todo"]) == 1
        assert parsed.warnings["todo"][0]["file"] == "docs/pitches/test/SLICE_SPEC.md"
        assert len(parsed.errors) == 0

    def test_parse_multiple_todos(self):
        """Parse multiple TODO warnings."""
        result = RunResult(
            stdout=(
                "WARN: TODO found in docs/pitches/test/SLICE_SPEC.md\n"
                "WARN: TODO found in docs/pitches/test/BUILD_TICKETS.md\n"
            ),
            stderr="",
            exit_code=0,
        )

        parsed = parse_validator_output(result)

        assert len(parsed.warnings["todo"]) == 2
        assert parsed.warnings["todo"][0]["file"] == "docs/pitches/test/SLICE_SPEC.md"
        assert parsed.warnings["todo"][1]["file"] == "docs/pitches/test/BUILD_TICKETS.md"

    def test_parse_forbidden_keyword(self):
        """Parse forbidden keyword warnings correctly."""
        result = RunResult(
            stdout="WARN: Forbidden keyword 'open world' found in docs/pitches/test/PITCH_ONE_PAGER.md\n",
            stderr="",
            exit_code=0,
        )

        parsed = parse_validator_output(result)

        assert len(parsed.warnings["forbidden"]) == 1
        assert parsed.warnings["forbidden"][0]["keyword"] == "open world"
        assert parsed.warnings["forbidden"][0]["file"] == "docs/pitches/test/PITCH_ONE_PAGER.md"

    def test_parse_multiple_forbidden(self):
        """Parse multiple forbidden keyword warnings."""
        result = RunResult(
            stdout=(
                "WARN: Forbidden keyword 'crafting' found in docs/pitches/test/PITCH_ONE_PAGER.md\n"
                "WARN: Forbidden keyword 'multiplayer' found in docs/pitches/test/SLICE_SPEC.md\n"
            ),
            stderr="",
            exit_code=0,
        )

        parsed = parse_validator_output(result)

        assert len(parsed.warnings["forbidden"]) == 2
        assert parsed.warnings["forbidden"][0]["keyword"] == "crafting"
        assert parsed.warnings["forbidden"][1]["keyword"] == "multiplayer"

    def test_parse_missing_file_error(self):
        """Parse missing file errors correctly."""
        result = RunResult(
            stdout="ERROR: Missing required file: docs/pitches/test/SLICE_SPEC.md\n",
            stderr="",
            exit_code=1,
        )

        parsed = parse_validator_output(result)

        assert len(parsed.errors) == 1
        assert parsed.errors[0]["type"] == "missing_file"
        assert parsed.errors[0]["file"] == "docs/pitches/test/SLICE_SPEC.md"

    def test_parse_missing_optional_file(self):
        """Parse missing optional file warnings."""
        result = RunResult(
            stdout="WARN: Missing optional file: PRESENTATION_BRIEF.md (recommended for NotebookLM export)\n",
            stderr="",
            exit_code=0,
        )

        parsed = parse_validator_output(result)

        assert len(parsed.warnings["missing_optional"]) == 1
        assert parsed.warnings["missing_optional"][0]["file"] == "PRESENTATION_BRIEF.md"

    def test_parse_missing_section(self):
        """Parse missing section warnings."""
        result = RunResult(
            stdout="WARN: Missing section 'Core Loop (One Sentence)' in docs/pitches/test/PRESENTATION_BRIEF.md\n",
            stderr="",
            exit_code=0,
        )

        parsed = parse_validator_output(result)

        assert len(parsed.warnings["missing_section"]) == 1
        assert parsed.warnings["missing_section"][0]["section"] == "Core Loop (One Sentence)"
        assert parsed.warnings["missing_section"][0]["file"] == "docs/pitches/test/PRESENTATION_BRIEF.md"

    def test_parse_mixed_output(self):
        """Parse mixed errors and warnings."""
        result = RunResult(
            stdout=(
                "ERROR: Missing required file: docs/pitches/test/SLICE_SPEC.md\n"
                "WARN: TODO found in docs/pitches/test/BUILD_TICKETS.md\n"
                "WARN: Forbidden keyword 'crafting' found in docs/pitches/test/PITCH_ONE_PAGER.md\n"
                "WARN: Missing optional file: PRESENTATION_BRIEF.md (recommended for NotebookLM export)\n"
            ),
            stderr="",
            exit_code=1,
        )

        parsed = parse_validator_output(result)

        assert len(parsed.errors) == 1
        assert len(parsed.warnings["todo"]) == 1
        assert len(parsed.warnings["forbidden"]) == 1
        assert len(parsed.warnings["missing_optional"]) == 1

    def test_parse_empty_output(self):
        """Parse empty output (valid pack)."""
        result = RunResult(
            stdout="",
            stderr="",
            exit_code=0,
        )

        parsed = parse_validator_output(result)

        assert len(parsed.errors) == 0
        assert len(parsed.warnings["todo"]) == 0
        assert len(parsed.warnings["forbidden"]) == 0

    def test_parse_unknown_warning(self):
        """Unknown warnings go to 'other' category."""
        result = RunResult(
            stdout="WARN: Some unknown warning message\n",
            stderr="",
            exit_code=0,
        )

        parsed = parse_validator_output(result)

        assert len(parsed.warnings["other"]) == 1
        assert parsed.warnings["other"][0]["line"] == "WARN: Some unknown warning message"

    def test_raw_output_preserved(self):
        """Raw output should be preserved in result."""
        result = RunResult(
            stdout="WARN: TODO found in test.md\n",
            stderr="Some error output",
            exit_code=1,
        )

        parsed = parse_validator_output(result)

        assert parsed.raw["stdout"] == "WARN: TODO found in test.md\n"
        assert parsed.raw["stderr"] == "Some error output"
        assert parsed.raw["exit_code"] == 1


class TestGetPackStatus:
    """Tests for get_pack_status function."""

    def test_status_valid(self):
        """Pack with no issues should be valid."""
        parsed = ParsedResult()
        assert get_pack_status(parsed) == "valid"

    def test_status_errors(self):
        """Pack with errors should have errors status."""
        parsed = ParsedResult()
        parsed.errors.append({"type": "missing_file", "file": "test.md"})
        assert get_pack_status(parsed) == "errors"

    def test_status_warnings_todo(self):
        """Pack with TODO warnings should have warnings status."""
        parsed = ParsedResult()
        parsed.warnings["todo"].append({"file": "test.md"})
        assert get_pack_status(parsed) == "warnings"

    def test_status_warnings_forbidden(self):
        """Pack with forbidden keyword warnings should have warnings status."""
        parsed = ParsedResult()
        parsed.warnings["forbidden"].append({"keyword": "crafting", "file": "test.md"})
        assert get_pack_status(parsed) == "warnings"

    def test_status_errors_takes_precedence(self):
        """Errors status should take precedence over warnings."""
        parsed = ParsedResult()
        parsed.errors.append({"type": "missing_file", "file": "test.md"})
        parsed.warnings["todo"].append({"file": "other.md"})
        assert get_pack_status(parsed) == "errors"


class TestParsedResultDict:
    """Tests for ParsedResult.to_dict method."""

    def test_to_dict_structure(self):
        """to_dict should return proper structure."""
        parsed = ParsedResult()
        parsed.errors.append({"type": "missing_file", "file": "test.md"})
        parsed.warnings["todo"].append({"file": "other.md"})
        parsed.raw = {"stdout": "test", "stderr": "", "exit_code": 1}

        result = parsed.to_dict()

        assert "errors" in result
        assert "warnings" in result
        assert "raw" in result
        assert len(result["errors"]) == 1
        assert len(result["warnings"]["todo"]) == 1
