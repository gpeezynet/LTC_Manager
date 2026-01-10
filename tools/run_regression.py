#!/usr/bin/env python3
"""
Run regression tests on the SliceFoundry pitch pack system.

This script:
1. Validates the template structure
2. Validates all example packs
3. Scores all example packs
4. Renders and exports bundles for example packs
5. Fails if any score < 70 (configurable) or exports fail

Exit code 0 = all tests passed
Exit code 1 = one or more tests failed
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

# Find repository root
SCRIPT_DIR = Path(__file__).parent.resolve()
REPO_ROOT = SCRIPT_DIR.parent

TEMPLATE_DIR = REPO_ROOT / "docs" / "pitches" / "_TEMPLATE"
EXAMPLE_PACKS_DIR = REPO_ROOT / "examples" / "packs"
EXPORTS_DIR = REPO_ROOT / "exports"
VALIDATE_SCRIPT = SCRIPT_DIR / "validate_pitch_pack.py"
SCORE_SCRIPT = SCRIPT_DIR / "score_pitch_pack.py"
RENDER_SCRIPT = SCRIPT_DIR / "render_pack.py"
EXPORT_SCRIPT = SCRIPT_DIR / "export_notebooklm_bundle.py"

REQUIRED_TEMPLATE_FILES = [
    "PITCH_ONE_PAGER.md",
    "SLICE_SPEC.md",
    "ACT1_LEVEL_GRAPH.md",
    "BUILD_TICKETS.md",
    "PLAYTEST_SCRIPT.md",
    "PRESENTATION_BRIEF.md",
    "ASSET_MANIFEST.yml",
    "DIALOGUE.yml",
]

REQUIRED_PACK_FILES = [
    "PITCH_ONE_PAGER.md",
    "SLICE_SPEC.md",
    "ACT1_LEVEL_GRAPH.md",
    "BUILD_TICKETS.md",
    "PLAYTEST_SCRIPT.md",
]


def run_command(cmd: list, description: str) -> tuple:
    """Run a command and return (success, output)."""
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=str(REPO_ROOT)
        )
        return result.returncode == 0, result.stdout + result.stderr
    except Exception as e:
        return False, str(e)


def validate_template() -> tuple:
    """Validate the template has all required files."""
    print("\n" + "=" * 60)
    print("VALIDATING TEMPLATE")
    print("=" * 60)

    if not TEMPLATE_DIR.is_dir():
        return False, f"Template directory not found: {TEMPLATE_DIR}"

    missing = []
    for filename in REQUIRED_TEMPLATE_FILES:
        filepath = TEMPLATE_DIR / filename
        if not filepath.is_file():
            missing.append(filename)

    if missing:
        return False, f"Missing template files: {', '.join(missing)}"

    print(f"  Template directory: {TEMPLATE_DIR}")
    print(f"  All {len(REQUIRED_TEMPLATE_FILES)} template files present")
    return True, "Template validation passed"


def find_example_packs() -> list:
    """Find all example pack directories."""
    if not EXAMPLE_PACKS_DIR.is_dir():
        return []

    packs = []
    for item in EXAMPLE_PACKS_DIR.iterdir():
        if item.is_dir() and not item.name.startswith("."):
            packs.append(item)

    return sorted(packs)


def validate_pack(pack_dir: Path) -> tuple:
    """Run validate_pitch_pack.py on a pack."""
    cmd = [sys.executable, str(VALIDATE_SCRIPT), str(pack_dir)]
    success, output = run_command(cmd, f"Validate {pack_dir.name}")
    return success, output


def score_pack(pack_dir: Path, threshold: int = 70) -> tuple:
    """Run score_pitch_pack.py on a pack and return (passed, score, output)."""
    cmd = [
        sys.executable,
        str(SCORE_SCRIPT),
        str(pack_dir),
        "--threshold", str(threshold),
        "--json"
    ]
    success, output = run_command(cmd, f"Score {pack_dir.name}")

    # Parse score from JSON output
    score = None
    try:
        data = json.loads(output)
        score = data.get("total_score", 0)
    except (json.JSONDecodeError, KeyError):
        pass

    return success, score, output


def render_pack(pack_dir: Path) -> tuple:
    """Run render_pack.py on a pack."""
    cmd = [sys.executable, str(RENDER_SCRIPT), str(pack_dir)]
    success, output = run_command(cmd, f"Render {pack_dir.name}")

    # Check if HTML was created
    pack_name = pack_dir.name
    html_path = EXPORTS_DIR / pack_name / "PACK_RENDER.html"

    if success and html_path.is_file():
        return True, f"Created {html_path}"
    elif success:
        return False, "Render command succeeded but HTML not found"
    else:
        return False, output


def export_bundle(pack_dir: Path) -> tuple:
    """Run export_notebooklm_bundle.py on a pack."""
    cmd = [sys.executable, str(EXPORT_SCRIPT), str(pack_dir)]
    success, output = run_command(cmd, f"Export bundle {pack_dir.name}")

    # Check if bundle was created with required files
    pack_name = pack_dir.name
    bundle_dir = EXPORTS_DIR / pack_name / "notebooklm_bundle"

    required_bundle_files = [
        "PACK_RENDER.html",
        "START_HERE_NOTEBOOKLM.md",
        "NOTEBOOKLM_STUDIO_PROMPTS.txt",
    ]

    if not success:
        return False, output

    if not bundle_dir.is_dir():
        return False, "Bundle directory not created"

    missing = []
    for filename in required_bundle_files:
        if not (bundle_dir / filename).is_file():
            missing.append(filename)

    if missing:
        return False, f"Missing bundle files: {', '.join(missing)}"

    return True, f"Created bundle at {bundle_dir}"


def cleanup_exports():
    """Clean up exports directory before tests."""
    if EXPORTS_DIR.is_dir():
        shutil.rmtree(EXPORTS_DIR)


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Run regression tests on SliceFoundry pitch packs."
    )
    parser.add_argument(
        "--threshold", "-t",
        type=int,
        default=70,
        help="Minimum passing score (default: 70)"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show detailed output"
    )
    parser.add_argument(
        "--no-cleanup",
        action="store_true",
        help="Don't clean up exports directory before tests"
    )
    args = parser.parse_args()

    print("\n" + "#" * 60)
    print("# SLICEFOUNDRY REGRESSION TEST SUITE")
    print("#" * 60)

    # Clean up exports before testing
    if not args.no_cleanup:
        cleanup_exports()

    all_passed = True
    results = []

    # 1. Validate template
    template_ok, template_msg = validate_template()
    results.append(("Template Validation", template_ok, template_msg))
    if not template_ok:
        all_passed = False
        print(f"  FAIL: {template_msg}")
    else:
        print(f"  PASS: {template_msg}")

    # 2. Find and process example packs
    packs = find_example_packs()

    if not packs:
        print("\n" + "=" * 60)
        print("WARNING: No example packs found in examples/packs/")
        print("=" * 60)
        all_passed = False
        results.append(("Example Packs", False, "No example packs found"))
    else:
        print("\n" + "=" * 60)
        print(f"VALIDATING, SCORING & EXPORTING {len(packs)} EXAMPLE PACKS")
        print("=" * 60)

        for pack_dir in packs:
            pack_name = pack_dir.name
            print(f"\n--- {pack_name} ---")

            # Validate
            valid_ok, valid_output = validate_pack(pack_dir)
            if not valid_ok:
                all_passed = False
                results.append((f"{pack_name} Validation", False, valid_output))
                print(f"  Validation: FAIL")
                if args.verbose:
                    print(f"    {valid_output.strip()}")
                continue
            else:
                results.append((f"{pack_name} Validation", True, "Passed"))
                print(f"  Validation: PASS")

            # Score
            score_ok, score, score_output = score_pack(pack_dir, args.threshold)
            score_str = f"{score}/100" if score is not None else "N/A"

            if not score_ok:
                all_passed = False
                results.append((f"{pack_name} Score", False, f"Score {score_str} < {args.threshold}"))
                print(f"  Score: {score_str} FAIL (threshold: {args.threshold})")
            else:
                results.append((f"{pack_name} Score", True, f"Score {score_str}"))
                print(f"  Score: {score_str} PASS")

            if args.verbose and score_output:
                try:
                    data = json.loads(score_output)
                    for dim in data.get("breakdown", []):
                        print(f"    {dim['dimension']}: {dim['score']}/{dim['max']}")
                except (json.JSONDecodeError, KeyError):
                    pass

            # Render
            render_ok, render_msg = render_pack(pack_dir)
            if not render_ok:
                all_passed = False
                results.append((f"{pack_name} Render", False, render_msg))
                print(f"  Render: FAIL")
                if args.verbose:
                    print(f"    {render_msg}")
            else:
                results.append((f"{pack_name} Render", True, render_msg))
                print(f"  Render: PASS")

            # Export bundle
            export_ok, export_msg = export_bundle(pack_dir)
            if not export_ok:
                all_passed = False
                results.append((f"{pack_name} Export", False, export_msg))
                print(f"  Export: FAIL")
                if args.verbose:
                    print(f"    {export_msg}")
            else:
                results.append((f"{pack_name} Export", True, export_msg))
                print(f"  Export: PASS")

    # 3. Summary
    print("\n" + "=" * 60)
    print("REGRESSION TEST SUMMARY")
    print("=" * 60)

    passed_count = sum(1 for _, ok, _ in results if ok)
    failed_count = sum(1 for _, ok, _ in results if not ok)

    print(f"\nTotal tests: {len(results)}")
    print(f"Passed: {passed_count}")
    print(f"Failed: {failed_count}")

    if failed_count > 0:
        print("\nFailed tests:")
        for name, ok, msg in results:
            if not ok:
                print(f"  - {name}: {msg}")

    print()
    if all_passed:
        print("RESULT: ALL TESTS PASSED")
        return 0
    else:
        print("RESULT: SOME TESTS FAILED")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
