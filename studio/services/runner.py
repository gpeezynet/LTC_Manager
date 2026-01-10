"""
Validator subprocess runner.

Runs the validate_pitch_pack.py script and captures output.
"""

import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from .packs import safe_resolve_pack


@dataclass
class RunResult:
    """Result of running the validator."""
    stdout: str
    stderr: str
    exit_code: int


def get_validator_path() -> Path:
    """Get the path to the validator script."""
    studio_dir = Path(__file__).resolve().parent.parent
    repo_root = studio_dir.parent
    return repo_root / "tools" / "validate_pitch_pack.py"


def run_validator(codename: str) -> RunResult:
    """
    Run the validator on a pack.

    Args:
        codename: The pack codename to validate

    Returns:
        RunResult with stdout, stderr, and exit_code
    """
    # Safely resolve the pack path (will raise if invalid)
    pack_path = safe_resolve_pack(codename)
    validator_path = get_validator_path()

    if not validator_path.is_file():
        return RunResult(
            stdout="",
            stderr=f"Validator script not found: {validator_path}",
            exit_code=2,
        )

    result = subprocess.run(
        [sys.executable, str(validator_path), str(pack_path)],
        capture_output=True,
        text=True,
        timeout=30,  # 30 second timeout
    )

    return RunResult(
        stdout=result.stdout,
        stderr=result.stderr,
        exit_code=result.returncode,
    )
