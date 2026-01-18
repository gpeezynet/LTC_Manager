#!/usr/bin/env python3
"""
SliceFoundry CLI - Unified command-line interface for pitch pack management.

Usage:
    slicefoundry serve              Start the web UI
    slicefoundry validate <pack>    Validate a pitch pack
    slicefoundry score <pack>       Score a pitch pack (0-100)
    slicefoundry render <pack>      Render pack to HTML/PDF
    slicefoundry export <pack>      Export for NotebookLM
    slicefoundry new <codename>     Create a new pack from template
    slicefoundry prompt <idea>      Generate prompts from an idea file
    slicefoundry test               Run regression tests
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path


def get_package_root() -> Path:
    """Get the root directory of the slicefoundry package."""
    return Path(__file__).parent.parent


def run_tool(tool_name: str, args: list[str]) -> int:
    """Run a tool script from the tools directory."""
    root = get_package_root()
    tool_path = root / "tools" / tool_name

    if not tool_path.exists():
        print(f"Error: Tool not found: {tool_path}", file=sys.stderr)
        return 1

    cmd = [sys.executable, str(tool_path)] + args
    result = subprocess.run(cmd, cwd=str(root))
    return result.returncode


def cmd_serve(args: argparse.Namespace) -> int:
    """Start the SliceFoundry Studio web server."""
    root = get_package_root()

    host = args.host or "127.0.0.1"
    port = args.port or 8000

    print(f"Starting SliceFoundry Studio at http://{host}:{port}")
    print("Press Ctrl+C to stop\n")

    cmd = [
        sys.executable, "-m", "uvicorn",
        "studio.app:app",
        "--host", host,
        "--port", str(port),
    ]

    if args.reload:
        cmd.append("--reload")

    result = subprocess.run(cmd, cwd=str(root))
    return result.returncode


def cmd_validate(args: argparse.Namespace) -> int:
    """Validate a pitch pack."""
    return run_tool("validate_pitch_pack.py", [args.pack])


def cmd_score(args: argparse.Namespace) -> int:
    """Score a pitch pack."""
    tool_args = [args.pack]

    if args.threshold:
        tool_args.extend(["--threshold", str(args.threshold)])
    if args.json:
        tool_args.append("--json")
    if args.quiet:
        tool_args.append("--quiet")

    return run_tool("score_pitch_pack.py", tool_args)


def cmd_render(args: argparse.Namespace) -> int:
    """Render a pack to HTML/PDF."""
    return run_tool("render_pack.py", [args.pack])


def cmd_export(args: argparse.Namespace) -> int:
    """Export a pack for NotebookLM."""
    return run_tool("export_notebooklm_bundle.py", [args.pack])


def cmd_new(args: argparse.Namespace) -> int:
    """Create a new pitch pack from template."""
    root = get_package_root()
    template_dir = root / "docs" / "pitches" / "_TEMPLATE"
    target_dir = root / "docs" / "pitches" / args.codename

    if target_dir.exists():
        print(f"Error: Pack already exists: {target_dir}", file=sys.stderr)
        return 1

    if not template_dir.exists():
        print(f"Error: Template not found: {template_dir}", file=sys.stderr)
        return 1

    # Create the new pack directory
    target_dir.mkdir(parents=True)

    # Copy and process template files
    title = args.title or args.codename.replace("_", " ").title()

    for template_file in template_dir.iterdir():
        if template_file.is_file():
            content = template_file.read_text(encoding="utf-8")
            # Replace template placeholders
            content = content.replace("{{TITLE}}", title)
            content = content.replace("{{CODENAME}}", args.codename)
            content = content.replace("{{ TITLE }}", title)
            content = content.replace("{{ CODENAME }}", args.codename)

            target_file = target_dir / template_file.name
            target_file.write_text(content, encoding="utf-8")

    print(f"Created new pitch pack: {target_dir}")
    print(f"Title: {title}")
    print(f"\nNext steps:")
    print(f"  1. Edit the files in {target_dir}")
    print(f"  2. Run: slicefoundry validate {target_dir}")
    print(f"  3. Run: slicefoundry score {target_dir}")

    return 0


def cmd_prompt(args: argparse.Namespace) -> int:
    """Generate prompts from an idea file."""
    tool_args = [args.idea]

    if args.platform:
        tool_args.extend(["--platform", args.platform])
    if args.camera:
        tool_args.extend(["--camera", args.camera])
    if args.vibe:
        tool_args.extend(["--vibe", args.vibe])
    if args.session_length:
        tool_args.extend(["--session-length", args.session_length])

    return run_tool("fill_prompt_bundle.py", tool_args)


def cmd_test(args: argparse.Namespace) -> int:
    """Run regression tests."""
    return run_tool("run_regression.py", [])


def main() -> int:
    """Main entry point for the SliceFoundry CLI."""
    parser = argparse.ArgumentParser(
        prog="slicefoundry",
        description="SliceFoundry - A pitch-pack factory for game vertical slice prototypes",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  slicefoundry serve                    Start the web UI
  slicefoundry serve --port 3000        Start on a different port
  slicefoundry validate docs/pitches/my_game
  slicefoundry score docs/pitches/my_game --threshold 80
  slicefoundry new my_game --title "My Awesome Game"
  slicefoundry prompt examples/ideas/lighthouse_keeper.txt
        """
    )

    parser.add_argument(
        "--version", "-V",
        action="version",
        version="%(prog)s 1.0.0"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # serve command
    serve_parser = subparsers.add_parser("serve", help="Start the SliceFoundry Studio web server")
    serve_parser.add_argument("--host", default="127.0.0.1", help="Host to bind to (default: 127.0.0.1)")
    serve_parser.add_argument("--port", "-p", type=int, default=8000, help="Port to bind to (default: 8000)")
    serve_parser.add_argument("--reload", "-r", action="store_true", help="Enable auto-reload for development")
    serve_parser.set_defaults(func=cmd_serve)

    # validate command
    validate_parser = subparsers.add_parser("validate", help="Validate a pitch pack")
    validate_parser.add_argument("pack", help="Path to the pitch pack directory")
    validate_parser.set_defaults(func=cmd_validate)

    # score command
    score_parser = subparsers.add_parser("score", help="Score a pitch pack (0-100)")
    score_parser.add_argument("pack", help="Path to the pitch pack directory")
    score_parser.add_argument("--threshold", "-t", type=int, help="Pass threshold (default: 70)")
    score_parser.add_argument("--json", "-j", action="store_true", help="Output as JSON")
    score_parser.add_argument("--quiet", "-q", action="store_true", help="Only output the score")
    score_parser.set_defaults(func=cmd_score)

    # render command
    render_parser = subparsers.add_parser("render", help="Render a pack to HTML/PDF")
    render_parser.add_argument("pack", help="Path to the pitch pack directory")
    render_parser.set_defaults(func=cmd_render)

    # export command
    export_parser = subparsers.add_parser("export", help="Export a pack for NotebookLM")
    export_parser.add_argument("pack", help="Path to the pitch pack directory")
    export_parser.set_defaults(func=cmd_export)

    # new command
    new_parser = subparsers.add_parser("new", help="Create a new pitch pack from template")
    new_parser.add_argument("codename", help="Codename for the new pack (e.g., my_game)")
    new_parser.add_argument("--title", "-t", help="Title for the pack (default: derived from codename)")
    new_parser.set_defaults(func=cmd_new)

    # prompt command
    prompt_parser = subparsers.add_parser("prompt", help="Generate prompts from an idea file")
    prompt_parser.add_argument("idea", help="Path to the idea file (or - for stdin)")
    prompt_parser.add_argument("--platform", help="Target platform (e.g., PC, Console)")
    prompt_parser.add_argument("--camera", help="Camera style (e.g., First-person, Top-down)")
    prompt_parser.add_argument("--vibe", help="Game vibe (e.g., tense, relaxing)")
    prompt_parser.add_argument("--session-length", help="Target session length (e.g., 10 minutes)")
    prompt_parser.set_defaults(func=cmd_prompt)

    # test command
    test_parser = subparsers.add_parser("test", help="Run regression tests")
    test_parser.set_defaults(func=cmd_test)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
