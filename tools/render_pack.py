#!/usr/bin/env python3
"""
Render a pitch pack to HTML (and optionally PDF).

Input: path to pack folder
Output: exports/<slug>/PACK_RENDER.html

Concatenates in order:
1. PITCH_ONE_PAGER.md
2. SLICE_SPEC.md
3. ACT1_LEVEL_GRAPH.md
4. BUILD_TICKETS.md
5. PLAYTEST_SCRIPT.md
6. PRESENTATION_BRIEF.md (if present)

No external dependencies required for HTML output.
If pandoc is available, also produces PACK_RENDER.pdf.
"""

import argparse
import html
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
REPO_ROOT = SCRIPT_DIR.parent

RENDER_ORDER = [
    ("PITCH_ONE_PAGER.md", "Pitch One Pager", True),
    ("SLICE_SPEC.md", "Slice Spec", True),
    ("ACT1_LEVEL_GRAPH.md", "Level Graph", True),
    ("BUILD_TICKETS.md", "Build Tickets", True),
    ("PLAYTEST_SCRIPT.md", "Playtest Script", True),
    ("PRESENTATION_BRIEF.md", "Presentation Brief", False),
]

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} - Pitch Pack</title>
    <style>
        :root {{
            --bg: #1a1a2e;
            --fg: #eaeaea;
            --accent: #00d9ff;
            --border: #333;
            --code-bg: #0f0f1a;
        }}
        * {{ box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            background: var(--bg);
            color: var(--fg);
            line-height: 1.6;
            max-width: 900px;
            margin: 0 auto;
            padding: 2rem;
        }}
        h1 {{
            color: var(--accent);
            border-bottom: 2px solid var(--accent);
            padding-bottom: 0.5rem;
            margin-top: 3rem;
        }}
        h1:first-child {{ margin-top: 0; }}
        h2 {{
            color: var(--accent);
            margin-top: 2rem;
        }}
        h3 {{ color: #888; }}
        a {{ color: var(--accent); }}
        code {{
            background: var(--code-bg);
            padding: 0.2rem 0.4rem;
            border-radius: 3px;
            font-size: 0.9em;
        }}
        pre {{
            background: var(--code-bg);
            padding: 1rem;
            border-radius: 5px;
            overflow-x: auto;
            border: 1px solid var(--border);
        }}
        pre code {{
            background: none;
            padding: 0;
        }}
        ul, ol {{
            padding-left: 1.5rem;
        }}
        li {{
            margin-bottom: 0.5rem;
        }}
        hr {{
            border: none;
            border-top: 1px solid var(--border);
            margin: 3rem 0;
        }}
        .section-divider {{
            border-top: 3px solid var(--accent);
            margin: 4rem 0 2rem 0;
        }}
        .toc {{
            background: var(--code-bg);
            padding: 1.5rem;
            border-radius: 5px;
            margin-bottom: 2rem;
        }}
        .toc h2 {{
            margin-top: 0;
            color: var(--fg);
        }}
        .toc ul {{
            list-style: none;
            padding-left: 0;
        }}
        .toc li {{
            margin-bottom: 0.3rem;
        }}
        .print-note {{
            background: #2a2a4e;
            padding: 1rem;
            border-radius: 5px;
            margin-top: 3rem;
            font-size: 0.9em;
        }}
        @media print {{
            body {{
                background: white;
                color: black;
                max-width: none;
            }}
            h1, h2 {{ color: #333; }}
            .toc, .print-note {{ display: none; }}
            pre {{ border: 1px solid #ccc; }}
        }}
    </style>
</head>
<body>
    <div class="toc">
        <h2>Contents</h2>
        <ul>
{toc}
        </ul>
    </div>
{content}
    <div class="print-note">
        <strong>Export to PDF:</strong> Use your browser's Print function (Ctrl+P / Cmd+P) and select "Save as PDF".
    </div>
</body>
</html>
"""


def read_file(path: Path) -> str:
    """Read a file with UTF-8 encoding."""
    if not path.is_file():
        return ""
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def markdown_to_html(md: str) -> str:
    """
    Convert markdown to HTML.
    Simple implementation without external dependencies.
    """
    lines = md.split("\n")
    result = []
    in_code_block = False
    in_list = False
    list_type = None

    for line in lines:
        # Code blocks
        if line.startswith("```"):
            if in_code_block:
                result.append("</code></pre>")
                in_code_block = False
            else:
                lang = line[3:].strip()
                result.append(f'<pre><code class="language-{lang}">')
                in_code_block = True
            continue

        if in_code_block:
            result.append(html.escape(line))
            continue

        # Close list if needed
        stripped = line.strip()
        is_list_item = stripped.startswith("- ") or stripped.startswith("* ") or re.match(r"^\d+\.\s", stripped)

        if in_list and not is_list_item and stripped:
            result.append(f"</{list_type}>")
            in_list = False
            list_type = None

        # Headers
        if line.startswith("# "):
            result.append(f"<h1>{html.escape(line[2:])}</h1>")
        elif line.startswith("## "):
            result.append(f"<h2>{html.escape(line[3:])}</h2>")
        elif line.startswith("### "):
            result.append(f"<h3>{html.escape(line[4:])}</h3>")
        # Horizontal rule
        elif line.strip() == "---":
            result.append("<hr>")
        # Unordered list
        elif stripped.startswith("- ") or stripped.startswith("* "):
            if not in_list:
                result.append("<ul>")
                in_list = True
                list_type = "ul"
            content = stripped[2:]
            # Handle bold
            content = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", content)
            result.append(f"<li>{html.escape(content).replace('&lt;strong&gt;', '<strong>').replace('&lt;/strong&gt;', '</strong>')}</li>")
        # Ordered list
        elif re.match(r"^\d+\.\s", stripped):
            if not in_list:
                result.append("<ol>")
                in_list = True
                list_type = "ol"
            content = re.sub(r"^\d+\.\s", "", stripped)
            content = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", content)
            result.append(f"<li>{html.escape(content).replace('&lt;strong&gt;', '<strong>').replace('&lt;/strong&gt;', '</strong>')}</li>")
        # Empty line
        elif not stripped:
            result.append("")
        # Regular paragraph
        else:
            # Handle inline formatting
            text = html.escape(line)
            # Bold
            text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
            # Inline code
            text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
            result.append(f"<p>{text}</p>")

    # Close any open list
    if in_list:
        result.append(f"</{list_type}>")

    return "\n".join(result)


def render_pack(pack_dir: Path, output_dir: Path) -> tuple:
    """
    Render a pack to HTML.
    Returns (success, html_path, pdf_path or None).
    """
    pack_name = pack_dir.name

    # Collect sections
    sections = []
    toc_items = []

    for filename, section_name, required in RENDER_ORDER:
        filepath = pack_dir / filename
        if not filepath.is_file():
            if required:
                return False, None, None
            continue

        content = read_file(filepath)
        if content:
            section_id = section_name.lower().replace(" ", "-")
            sections.append({
                "id": section_id,
                "name": section_name,
                "content": content,
            })
            toc_items.append(f'            <li><a href="#{section_id}">{section_name}</a></li>')

    if not sections:
        return False, None, None

    # Build HTML content
    html_sections = []
    for i, section in enumerate(sections):
        if i > 0:
            html_sections.append('<div class="section-divider"></div>')
        html_sections.append(f'<section id="{section["id"]}">')
        html_sections.append(markdown_to_html(section["content"]))
        html_sections.append("</section>")

    # Generate title from first H1 or pack name
    title = pack_name
    first_content = sections[0]["content"]
    h1_match = re.search(r"^#\s+(.+)$", first_content, re.MULTILINE)
    if h1_match:
        title = h1_match.group(1).split(" - ")[0].strip()

    # Assemble HTML
    full_html = HTML_TEMPLATE.format(
        title=html.escape(title),
        toc="\n".join(toc_items),
        content="\n".join(html_sections),
    )

    # Ensure output directory exists
    output_dir.mkdir(parents=True, exist_ok=True)

    # Write HTML
    html_path = output_dir / "PACK_RENDER.html"
    with open(html_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(full_html)

    # Try to generate PDF with pandoc if available
    pdf_path = None
    if shutil.which("pandoc"):
        pdf_path = output_dir / "PACK_RENDER.pdf"
        try:
            # Create a combined markdown file for pandoc
            combined_md = output_dir / "_combined.md"
            with open(combined_md, "w", encoding="utf-8", newline="\n") as f:
                for section in sections:
                    f.write(section["content"])
                    f.write("\n\n---\n\n")

            subprocess.run(
                ["pandoc", str(combined_md), "-o", str(pdf_path), "--pdf-engine=pdflatex"],
                capture_output=True,
                check=True
            )
            combined_md.unlink()  # Clean up temp file
        except (subprocess.CalledProcessError, FileNotFoundError):
            pdf_path = None
            # Clean up temp file if it exists
            if (output_dir / "_combined.md").exists():
                (output_dir / "_combined.md").unlink()

    return True, html_path, pdf_path


def main():
    parser = argparse.ArgumentParser(
        description="Render a pitch pack to HTML (and optionally PDF)."
    )
    parser.add_argument("pack_dir", help="Path to the pitch pack directory")
    parser.add_argument(
        "--output", "-o",
        help="Output directory (default: exports/<pack_name>/)"
    )
    args = parser.parse_args()

    pack_dir = Path(args.pack_dir).resolve()
    if not pack_dir.is_dir():
        print(f"ERROR: Not a directory: {pack_dir}", file=sys.stderr)
        return 1

    pack_name = pack_dir.name
    if args.output:
        output_dir = Path(args.output).resolve()
    else:
        output_dir = REPO_ROOT / "exports" / pack_name

    print(f"Rendering pack: {pack_name}")
    print(f"Output directory: {output_dir}")

    success, html_path, pdf_path = render_pack(pack_dir, output_dir)

    if not success:
        print("ERROR: Failed to render pack (missing required files?)", file=sys.stderr)
        return 1

    print(f"\nCreated: {html_path}")
    if pdf_path:
        print(f"Created: {pdf_path}")
    else:
        print("Note: PDF not generated (pandoc not available or failed)")
        print("      Use browser Print > Save as PDF for PDF export")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
