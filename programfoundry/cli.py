#!/usr/bin/env python3
"""
ProgramFoundry CLI - Transform ideas into actionable program specifications.

Usage:
    programfoundry new <name>           Create a new spec from template
    programfoundry list                 List all specs
    programfoundry validate <spec>      Validate a spec for completeness
    programfoundry score <spec>         Score spec quality (0-100)
"""

import argparse
import shutil
import sys
from pathlib import Path


def get_package_root() -> Path:
    """Get the root directory of the repository."""
    return Path(__file__).parent.parent


def get_programs_dir() -> Path:
    """Get the programs directory."""
    return get_package_root() / "docs" / "programs"


def get_template_dir() -> Path:
    """Get the template directory."""
    return get_programs_dir() / "_TEMPLATE"


# =============================================================================
# Commands
# =============================================================================

def cmd_new(args: argparse.Namespace) -> int:
    """Create a new spec from template."""
    template_dir = get_template_dir()
    target_dir = get_programs_dir() / args.name

    if target_dir.exists():
        print(f"Error: Spec already exists: {target_dir}", file=sys.stderr)
        return 1

    if not template_dir.exists():
        print(f"Error: Template not found: {template_dir}", file=sys.stderr)
        return 1

    # Copy template
    shutil.copytree(template_dir, target_dir)

    # Replace placeholders in files
    title = args.title or args.name.replace("_", " ").title()

    for file_path in target_dir.iterdir():
        if file_path.is_file() and file_path.suffix == ".md":
            content = file_path.read_text(encoding="utf-8")
            content = content.replace("{{TITLE}}", title)
            content = content.replace("{{NAME}}", args.name)
            content = content.replace("{{ TITLE }}", title)
            content = content.replace("{{ NAME }}", args.name)
            file_path.write_text(content, encoding="utf-8")

    print(f"Created new spec: {target_dir}")
    print(f"Title: {title}")
    print()
    print("Next steps:")
    print(f"  1. Edit files in {target_dir}")
    print(f"  2. Replace all TODO markers with real content")
    print(f"  3. Run: programfoundry validate {target_dir}")

    return 0


def cmd_list(args: argparse.Namespace) -> int:
    """List all specs."""
    programs_dir = get_programs_dir()

    if not programs_dir.exists():
        print("No programs directory found.")
        return 0

    specs = []
    for item in sorted(programs_dir.iterdir()):
        if item.is_dir() and not item.name.startswith("_"):
            # Check completeness
            required = ["CONCEPT.md", "ARCHITECTURE.md", "API_SPEC.md",
                       "BUILD_TICKETS.md", "TEST_PLAN.md", "TECH_STACK.md"]
            present = sum(1 for f in required if (item / f).exists())

            # Check for TODOs
            todo_count = 0
            for f in required:
                fpath = item / f
                if fpath.exists():
                    content = fpath.read_text(encoding="utf-8")
                    todo_count += content.count("TODO")

            status = "complete" if present == 6 and todo_count == 0 else f"{present}/6 files, {todo_count} TODOs"
            specs.append((item.name, status))

    if not specs:
        print("No specs found. Create one with: programfoundry new <name>")
        return 0

    print("Program Specifications:")
    print("-" * 50)
    for name, status in specs:
        print(f"  {name:<25} [{status}]")

    print()
    print(f"Location: {programs_dir}")

    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    """Validate a spec for completeness."""
    spec_path = Path(args.spec).resolve()

    if not spec_path.is_dir():
        print(f"Error: Not a directory: {spec_path}", file=sys.stderr)
        return 2

    required_files = [
        "CONCEPT.md",
        "ARCHITECTURE.md",
        "API_SPEC.md",
        "BUILD_TICKETS.md",
        "TEST_PLAN.md",
        "TECH_STACK.md",
    ]

    errors = []
    warnings = []

    # Check required files
    for filename in required_files:
        file_path = spec_path / filename
        if not file_path.exists():
            errors.append(f"Missing required file: {filename}")
        else:
            content = file_path.read_text(encoding="utf-8")

            # Check for TODOs
            lines = content.split("\n")
            for i, line in enumerate(lines, 1):
                if "TODO" in line:
                    warnings.append(f"TODO found in {filename}:{i}")

            # Check for empty sections
            if len(content.strip()) < 100:
                warnings.append(f"{filename} seems too short (< 100 chars)")

    # Print results
    print(f"Validating: {spec_path.name}")
    print("=" * 50)

    if errors:
        print(f"\nERRORS ({len(errors)}):")
        for err in errors:
            print(f"  [X] {err}")

    if warnings:
        print(f"\nWARNINGS ({len(warnings)}):")
        for warn in warnings[:20]:  # Limit output
            print(f"  [!] {warn}")
        if len(warnings) > 20:
            print(f"  ... and {len(warnings) - 20} more")

    if not errors and not warnings:
        print("\n[OK] Spec is complete and has no TODO markers!")
        return 0
    elif not errors:
        print(f"\n[WARN] Spec has {len(warnings)} warnings (TODOs remaining)")
        return 0
    else:
        print(f"\n[FAIL] Spec has {len(errors)} errors")
        return 1


def cmd_score(args: argparse.Namespace) -> int:
    """Score a spec's quality."""
    spec_path = Path(args.spec).resolve()

    if not spec_path.is_dir():
        print(f"Error: Not a directory: {spec_path}", file=sys.stderr)
        return 2

    try:
        from .scoring import score_spec
        from .types import ScoreCategory

        report = score_spec(spec_path, threshold=args.threshold or 70)

        print(f"Scoring: {spec_path.name}")
        print("=" * 50)
        print()

        # Show breakdown
        print("Breakdown:")
        for cat in ScoreCategory:
            cat_score = report.breakdown.get(cat)
            if cat_score:
                bar_filled = int(cat_score.score / cat_score.max_score * 10)
                bar = "█" * bar_filled + "░" * (10 - bar_filled)
                print(f"  {cat.value:<15} {bar} {cat_score.score:>2}/{cat_score.max_score}")

        print()
        print(f"TOTAL: {report.total_score}/100 (threshold: {report.threshold})")

        if report.passed:
            print("[PASS]")
        else:
            print("[FAIL]")

        # Show feedback
        if report.feedback and not args.quiet:
            print()
            print("Feedback:")
            for fb in report.feedback[:10]:
                severity_mark = {"error": "X", "warning": "!", "info": "i"}
                mark = severity_mark.get(fb.severity.value, "?")
                print(f"  [{mark}] {fb.file}: {fb.message}")

        return 0 if report.passed else 1

    except ImportError as e:
        print(f"Error: Scoring not fully implemented yet: {e}", file=sys.stderr)
        return 2


# =============================================================================
# Main
# =============================================================================

def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        prog="programfoundry",
        description="Transform ideas into actionable program specifications",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  programfoundry new my_cli_tool             Create a new spec
  programfoundry new my_api --title "My API" Create with custom title
  programfoundry list                        Show all specs
  programfoundry validate docs/programs/my_cli_tool
  programfoundry score docs/programs/my_cli_tool
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # new command
    new_parser = subparsers.add_parser("new", help="Create a new spec from template")
    new_parser.add_argument("name", help="Name for the new spec (e.g., my_project)")
    new_parser.add_argument("--title", "-t", help="Title (default: derived from name)")
    new_parser.set_defaults(func=cmd_new)

    # list command
    list_parser = subparsers.add_parser("list", help="List all specs")
    list_parser.set_defaults(func=cmd_list)

    # validate command
    validate_parser = subparsers.add_parser("validate", help="Validate a spec")
    validate_parser.add_argument("spec", help="Path to the spec directory")
    validate_parser.set_defaults(func=cmd_validate)

    # score command
    score_parser = subparsers.add_parser("score", help="Score spec quality (0-100)")
    score_parser.add_argument("spec", help="Path to the spec directory")
    score_parser.add_argument("--threshold", "-t", type=int, default=70,
                              help="Pass threshold (default: 70)")
    score_parser.add_argument("--quiet", "-q", action="store_true",
                              help="Hide detailed feedback")
    score_parser.set_defaults(func=cmd_score)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
