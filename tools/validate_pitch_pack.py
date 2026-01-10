#!/usr/bin/env python3
"""
Validate a pitch pack folder against SliceFoundry requirements.

Checks:
- All required files exist
- No TODO markers in content
- No forbidden keywords outside allowed contexts
- Optional files (PRESENTATION_BRIEF.md, ASSET_MANIFEST.yml, DIALOGUE.yml)
  are validated if present
"""

import os
import re
import sys

REQUIRED_FILES = [
    "PITCH_ONE_PAGER.md",
    "SLICE_SPEC.md",
    "ACT1_LEVEL_GRAPH.md",
    "PLAYTEST_SCRIPT.md",
    "BUILD_TICKETS.md",
]

OPTIONAL_FILES = [
    "PRESENTATION_BRIEF.md",
    "ASSET_MANIFEST.yml",
    "DIALOGUE.yml",
]

FORBIDDEN_KEYWORDS = [
    "open world",
    "economy",
    "currency",
    "crafting",
    "skill tree",
    "multiplayer",
]

NO_WORD_RE = re.compile(r"\bno\b", re.IGNORECASE)

# Required keys for YAML files
ASSET_MANIFEST_REQUIRED_KEYS = ["images"]
DIALOGUE_REQUIRED_KEYS = ["characters"]


def read_text(path):
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        return handle.read()


def validate_yaml_keys(text, required_keys, filename):
    """Simple YAML key validation without external dependencies."""
    warnings = []
    for key in required_keys:
        # Look for top-level key (starts at beginning of line, followed by colon)
        pattern = rf"^{re.escape(key)}:"
        if not re.search(pattern, text, re.MULTILINE):
            warnings.append(f"Missing required key '{key}' in {filename}")
    return warnings


def validate_presentation_brief(text, filepath):
    """Validate PRESENTATION_BRIEF.md has required sections."""
    warnings = []
    required_sections = [
        "Audience",
        "30-Second Pitch",
        "2-Minute Talk Track",
        "Core Loop (One Sentence)",
        "What We Are NOT Doing",
        "Playtest Goals",
        "Ask / Next Step",
    ]

    for section in required_sections:
        pattern = rf"^##\s+{re.escape(section)}"
        if not re.search(pattern, text, re.MULTILINE | re.IGNORECASE):
            warnings.append(f"Missing section '{section}' in {filepath}")

    return warnings


def main():
    if len(sys.argv) != 2:
        print("Usage: python tools/validate_pitch_pack.py <pitch_folder>")
        return 2

    pitch_dir = sys.argv[1]
    if not os.path.isdir(pitch_dir):
        print(f"ERROR: not a folder: {pitch_dir}")
        return 2

    errors = []
    warnings = []

    # Check required files
    for name in REQUIRED_FILES:
        path = os.path.join(pitch_dir, name)
        if not os.path.isfile(path):
            errors.append(f"Missing required file: {path}")

    # Check for PRESENTATION_BRIEF.md (optional but recommended)
    brief_path = os.path.join(pitch_dir, "PRESENTATION_BRIEF.md")
    if not os.path.isfile(brief_path):
        warnings.append(f"Missing optional file: PRESENTATION_BRIEF.md (recommended for NotebookLM export)")

    # Check TODO markers and forbidden keywords in required files
    todo_hits = []
    forbidden_hits = set()

    for name in REQUIRED_FILES:
        path = os.path.join(pitch_dir, name)
        if not os.path.isfile(path):
            continue

        text = read_text(path)
        if "TODO" in text:
            todo_hits.append(path)

        section = None
        subsection = None
        lines = text.splitlines()
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("## "):
                section = stripped[3:].strip()
                subsection = None
            elif stripped.startswith("### "):
                subsection = stripped[4:].strip()

            ignore_context = (
                section == "Scope Guardrails"
                or section == "What We Are NOT Doing"
                or (section == "In / Out of Scope" and subsection == "Out")
            )

            lower_line = line.lower()
            for keyword in FORBIDDEN_KEYWORDS:
                keyword_index = lower_line.find(keyword)
                if keyword_index == -1:
                    continue
                if ignore_context:
                    continue
                if any(match.start() < keyword_index for match in NO_WORD_RE.finditer(line)):
                    continue
                forbidden_hits.add((path, keyword))

    for path in todo_hits:
        warnings.append(f"TODO found in {path}")

    for path, keyword in sorted(forbidden_hits):
        warnings.append(f"Forbidden keyword '{keyword}' found in {path}")

    # Validate optional files if they exist
    if os.path.isfile(brief_path):
        text = read_text(brief_path)
        if "TODO" in text:
            warnings.append(f"TODO found in {brief_path}")
        brief_warnings = validate_presentation_brief(text, brief_path)
        warnings.extend(brief_warnings)

    asset_path = os.path.join(pitch_dir, "ASSET_MANIFEST.yml")
    if os.path.isfile(asset_path):
        text = read_text(asset_path)
        yaml_warnings = validate_yaml_keys(text, ASSET_MANIFEST_REQUIRED_KEYS, "ASSET_MANIFEST.yml")
        warnings.extend(yaml_warnings)

    dialogue_path = os.path.join(pitch_dir, "DIALOGUE.yml")
    if os.path.isfile(dialogue_path):
        text = read_text(dialogue_path)
        yaml_warnings = validate_yaml_keys(text, DIALOGUE_REQUIRED_KEYS, "DIALOGUE.yml")
        warnings.extend(yaml_warnings)

    # Print results
    for error in errors:
        print(f"ERROR: {error}")

    for warning in warnings:
        print(f"WARN: {warning}")

    if errors:
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
