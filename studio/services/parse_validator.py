"""
Parse validator output into structured JSON.

Parses the stdout from validate_pitch_pack.py into a structured format.
"""

import re
from dataclasses import dataclass, field
from typing import Any

from .runner import RunResult


# Regex patterns for parsing validator output
# Pattern: WARN: TODO found in <path>
TODO_PATTERN = re.compile(r"^WARN:\s+TODO found in\s+(.+)$")

# Pattern: WARN: Forbidden keyword '<keyword>' found in <path>
FORBIDDEN_PATTERN = re.compile(r"^WARN:\s+Forbidden keyword\s+'([^']+)'\s+found in\s+(.+)$")

# Pattern: ERROR: Missing required file: <path>
MISSING_FILE_PATTERN = re.compile(r"^ERROR:\s+Missing required file:\s+(.+)$")

# Pattern: WARN: Missing optional file: <file> (recommended...)
MISSING_OPTIONAL_PATTERN = re.compile(r"^WARN:\s+Missing optional file:\s+(\S+)")

# Pattern: WARN: Missing section '<section>' in <path>
MISSING_SECTION_PATTERN = re.compile(r"^WARN:\s+Missing section\s+'([^']+)'\s+in\s+(.+)$")

# Pattern: WARN: Missing required key '<key>' in <file>
MISSING_KEY_PATTERN = re.compile(r"^WARN:\s+Missing required key\s+'([^']+)'\s+in\s+(.+)$")


@dataclass
class ParsedResult:
    """Structured result from parsing validator output."""
    errors: list[dict] = field(default_factory=list)
    warnings: dict = field(default_factory=lambda: {
        "todo": [],
        "forbidden": [],
        "missing_optional": [],
        "missing_section": [],
        "missing_key": [],
        "other": [],
    })
    raw: dict = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "errors": self.errors,
            "warnings": self.warnings,
            "raw": self.raw,
        }


def parse_validator_output(result: RunResult) -> ParsedResult:
    """
    Parse validator output into structured format.

    Args:
        result: RunResult from running the validator

    Returns:
        ParsedResult with errors, warnings, and raw output
    """
    parsed = ParsedResult()
    parsed.raw = {
        "stdout": result.stdout,
        "stderr": result.stderr,
        "exit_code": result.exit_code,
    }

    lines = result.stdout.splitlines()

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Try to match each pattern
        match = MISSING_FILE_PATTERN.match(line)
        if match:
            parsed.errors.append({
                "type": "missing_file",
                "file": match.group(1),
            })
            continue

        match = TODO_PATTERN.match(line)
        if match:
            parsed.warnings["todo"].append({
                "file": match.group(1),
            })
            continue

        match = FORBIDDEN_PATTERN.match(line)
        if match:
            parsed.warnings["forbidden"].append({
                "keyword": match.group(1),
                "file": match.group(2),
            })
            continue

        match = MISSING_OPTIONAL_PATTERN.match(line)
        if match:
            parsed.warnings["missing_optional"].append({
                "file": match.group(1),
            })
            continue

        match = MISSING_SECTION_PATTERN.match(line)
        if match:
            parsed.warnings["missing_section"].append({
                "section": match.group(1),
                "file": match.group(2),
            })
            continue

        match = MISSING_KEY_PATTERN.match(line)
        if match:
            parsed.warnings["missing_key"].append({
                "key": match.group(1),
                "file": match.group(2),
            })
            continue

        # Unknown line - add to other
        if line.startswith("WARN:") or line.startswith("ERROR:"):
            parsed.warnings["other"].append({
                "line": line,
            })

    return parsed


def get_pack_status(parsed: ParsedResult) -> str:
    """
    Determine the overall status of a pack.

    Args:
        parsed: ParsedResult from parsing validator output

    Returns:
        Status string: 'valid', 'warnings', or 'errors'
    """
    if parsed.errors:
        return "errors"

    has_warnings = any(
        parsed.warnings[key]
        for key in parsed.warnings
    )

    if has_warnings:
        return "warnings"

    return "valid"
