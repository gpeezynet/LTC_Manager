"""
Tool runners for score, render, and export operations.

Runs the CLI tools via subprocess and returns structured results.
"""

import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from .packs import safe_resolve_pack, get_pitches_dir


@dataclass
class ToolResult:
    """Result of running a tool."""
    stdout: str
    stderr: str
    exit_code: int


@dataclass
class ScoreResult:
    """Parsed result from score tool."""
    score: Optional[int]
    raw: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "score": self.score,
            "raw": self.raw,
        }


@dataclass
class ExportResult:
    """Result from render or export tools."""
    outputs: list = field(default_factory=list)
    raw: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "outputs": self.outputs,
            "raw": self.raw,
        }


def get_repo_root() -> Path:
    """Get the repository root directory."""
    studio_dir = Path(__file__).resolve().parent.parent
    return studio_dir.parent


def get_exports_dir() -> Path:
    """Get the exports directory."""
    return get_repo_root() / "exports"


def get_tool_path(tool_name: str) -> Path:
    """Get the path to a tool script."""
    return get_repo_root() / "tools" / tool_name


def run_tool(tool_name: str, pack_path: Path) -> ToolResult:
    """
    Run a tool script on a pack.

    Args:
        tool_name: Name of the tool script (e.g., 'score_pitch_pack.py')
        pack_path: Path to the pack directory

    Returns:
        ToolResult with stdout, stderr, and exit_code
    """
    tool_path = get_tool_path(tool_name)

    if not tool_path.is_file():
        return ToolResult(
            stdout="",
            stderr=f"Tool script not found: {tool_path}",
            exit_code=2,
        )

    result = subprocess.run(
        [sys.executable, str(tool_path), str(pack_path)],
        capture_output=True,
        text=True,
        timeout=60,  # 60 second timeout for render/export
        cwd=str(get_repo_root()),  # Run from repo root for correct output paths
    )

    return ToolResult(
        stdout=result.stdout,
        stderr=result.stderr,
        exit_code=result.returncode,
    )


def run_score(codename: str) -> ScoreResult:
    """
    Run the score tool on a pack.

    Args:
        codename: The pack codename

    Returns:
        ScoreResult with parsed score and raw output
    """
    pack_path = safe_resolve_pack(codename)
    tool_result = run_tool("score_pitch_pack.py", pack_path)

    raw = {
        "stdout": tool_result.stdout,
        "stderr": tool_result.stderr,
        "exit_code": tool_result.exit_code,
    }

    # Parse score from stdout - look for "TOTAL: XX/100" pattern
    score = parse_score(tool_result.stdout)

    return ScoreResult(score=score, raw=raw)


def parse_score(stdout: str) -> Optional[int]:
    """
    Parse the score from tool output.

    Looks for patterns like:
    - "TOTAL: 88/100"
    - "Score: 75"

    Args:
        stdout: The tool's stdout

    Returns:
        Score as int (0-100) or None if not found
    """
    # Pattern 1: "TOTAL: XX/100"
    match = re.search(r"TOTAL:\s*(\d+)/100", stdout)
    if match:
        score = int(match.group(1))
        if 0 <= score <= 100:
            return score

    # Pattern 2: First standalone number 0-100 on a line with "score"
    for line in stdout.split("\n"):
        if "score" in line.lower():
            match = re.search(r"\b(\d{1,3})\b", line)
            if match:
                score = int(match.group(1))
                if 0 <= score <= 100:
                    return score

    return None


def run_render(codename: str) -> ExportResult:
    """
    Run the render tool on a pack.

    Args:
        codename: The pack codename

    Returns:
        ExportResult with output file paths and raw output
    """
    pack_path = safe_resolve_pack(codename)
    tool_result = run_tool("render_pack.py", pack_path)

    raw = {
        "stdout": tool_result.stdout,
        "stderr": tool_result.stderr,
        "exit_code": tool_result.exit_code,
    }

    outputs = parse_render_outputs(codename, tool_result.stdout)

    return ExportResult(outputs=outputs, raw=raw)


def run_export_notebooklm(codename: str) -> ExportResult:
    """
    Run the NotebookLM export tool on a pack.

    Args:
        codename: The pack codename

    Returns:
        ExportResult with output file paths and raw output
    """
    pack_path = safe_resolve_pack(codename)
    tool_result = run_tool("export_notebooklm_bundle.py", pack_path)

    raw = {
        "stdout": tool_result.stdout,
        "stderr": tool_result.stderr,
        "exit_code": tool_result.exit_code,
    }

    outputs = parse_export_outputs(codename, tool_result.stdout)

    return ExportResult(outputs=outputs, raw=raw)


def parse_render_outputs(codename: str, stdout: str) -> list:
    """
    Parse output file paths from render tool output.

    Args:
        codename: The pack codename
        stdout: The tool's stdout

    Returns:
        List of output dicts with 'path' and 'type' keys
    """
    outputs = []
    exports_dir = get_exports_dir()
    pack_exports = exports_dir / codename

    # Check for created files mentioned in output
    if pack_exports.is_dir():
        html_file = pack_exports / "PACK_RENDER.html"
        if html_file.is_file():
            outputs.append({
                "path": f"exports/{codename}/PACK_RENDER.html",
                "type": "html",
            })

        pdf_file = pack_exports / "PACK_RENDER.pdf"
        if pdf_file.is_file():
            outputs.append({
                "path": f"exports/{codename}/PACK_RENDER.pdf",
                "type": "pdf",
            })

    return outputs


def parse_export_outputs(codename: str, stdout: str) -> list:
    """
    Parse output file paths from NotebookLM export tool output.

    Args:
        codename: The pack codename
        stdout: The tool's stdout

    Returns:
        List of output dicts with 'path' and 'type' keys
    """
    outputs = []
    exports_dir = get_exports_dir()
    pack_exports = exports_dir / codename
    bundle_dir = pack_exports / "notebooklm_bundle"

    if bundle_dir.is_dir():
        # Add the bundle directory
        outputs.append({
            "path": f"exports/{codename}/notebooklm_bundle",
            "type": "bundle",
        })

        # Add individual files in bundle
        for item in bundle_dir.iterdir():
            if item.is_file():
                outputs.append({
                    "path": f"exports/{codename}/notebooklm_bundle/{item.name}",
                    "type": "file",
                })

    return outputs
