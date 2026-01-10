#!/usr/bin/env python3
"""
Pre-commit style check for SliceFoundry.

This script runs validation and regression tests before commits.
Can be installed as a git pre-commit hook.

Usage:
    python tools/pre_commit_check.py          # Run all checks
    python tools/pre_commit_check.py --quick  # Skip scoring, just validate

To install as git hook:
    cp tools/pre_commit_check.py .git/hooks/pre-commit
    chmod +x .git/hooks/pre-commit
"""

import os
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
REPO_ROOT = SCRIPT_DIR.parent


def check_line_endings() -> tuple:
    """Check for CRLF line endings in tracked files."""
    print("\nChecking line endings...")

    # Get list of staged files
    result = subprocess.run(
        ["git", "diff", "--cached", "--name-only"],
        capture_output=True,
        text=True,
        cwd=str(REPO_ROOT)
    )

    if result.returncode != 0:
        return True, "Could not get staged files (not a git repo?)"

    staged_files = [f.strip() for f in result.stdout.strip().split("\n") if f.strip()]

    if not staged_files:
        return True, "No staged files to check"

    crlf_files = []
    for filepath in staged_files:
        full_path = REPO_ROOT / filepath
        if not full_path.is_file():
            continue

        # Skip binary files
        ext = full_path.suffix.lower()
        if ext in [".png", ".jpg", ".gif", ".ico", ".pdf", ".exe", ".dll"]:
            continue

        try:
            with open(full_path, "rb") as f:
                content = f.read()
                if b"\r\n" in content:
                    crlf_files.append(filepath)
        except (IOError, OSError):
            continue

    if crlf_files:
        return False, f"CRLF line endings found in: {', '.join(crlf_files)}"

    return True, f"Checked {len(staged_files)} files, all use LF"


def check_template() -> tuple:
    """Check that the template has all required files."""
    print("\nValidating template...")

    template_dir = REPO_ROOT / "docs" / "pitches" / "_TEMPLATE"
    if not template_dir.is_dir():
        return False, f"Template directory not found: {template_dir}"

    required = [
        "PITCH_ONE_PAGER.md",
        "SLICE_SPEC.md",
        "ACT1_LEVEL_GRAPH.md",
        "BUILD_TICKETS.md",
        "PLAYTEST_SCRIPT.md",
    ]

    missing = [f for f in required if not (template_dir / f).is_file()]
    if missing:
        return False, f"Missing template files: {', '.join(missing)}"

    return True, "Template complete"


def run_regression(quick: bool = False) -> tuple:
    """Run the regression test suite."""
    print("\nRunning regression tests...")

    regression_script = SCRIPT_DIR / "run_regression.py"
    if not regression_script.is_file():
        return False, "Regression script not found"

    cmd = [sys.executable, str(regression_script)]
    if quick:
        # Quick mode: just validate, don't score
        cmd.append("--threshold")
        cmd.append("0")  # Accept any score

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        cwd=str(REPO_ROOT)
    )

    if result.returncode != 0:
        # Extract last few lines for error summary
        lines = result.stdout.strip().split("\n")
        summary = "\n".join(lines[-10:]) if len(lines) > 10 else result.stdout
        return False, f"Regression failed:\n{summary}"

    return True, "Regression passed"


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Pre-commit checks for SliceFoundry")
    parser.add_argument(
        "--quick", "-q",
        action="store_true",
        help="Quick mode: validate only, skip scoring"
    )
    parser.add_argument(
        "--skip-regression",
        action="store_true",
        help="Skip regression tests entirely"
    )
    args = parser.parse_args()

    print("=" * 60)
    print("SLICEFOUNDRY PRE-COMMIT CHECK")
    print("=" * 60)

    all_passed = True
    results = []

    # Check line endings
    ok, msg = check_line_endings()
    results.append(("Line Endings", ok, msg))
    status = "PASS" if ok else "FAIL"
    print(f"  Line Endings: {status}")
    if not ok:
        all_passed = False
        print(f"    {msg}")

    # Check template
    ok, msg = check_template()
    results.append(("Template", ok, msg))
    status = "PASS" if ok else "FAIL"
    print(f"  Template: {status}")
    if not ok:
        all_passed = False
        print(f"    {msg}")

    # Run regression (unless skipped)
    if not args.skip_regression:
        ok, msg = run_regression(quick=args.quick)
        results.append(("Regression", ok, msg))
        status = "PASS" if ok else "FAIL"
        print(f"  Regression: {status}")
        if not ok:
            all_passed = False
            # Only print summary, full output is verbose
            print(f"    (See full output above)")

    # Summary
    print("\n" + "=" * 60)
    if all_passed:
        print("PRE-COMMIT CHECK: PASSED")
        return 0
    else:
        print("PRE-COMMIT CHECK: FAILED")
        print("\nFix the issues above before committing.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
