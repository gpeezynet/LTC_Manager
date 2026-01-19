"""
PPTX pitch deck generation for SliceFoundry.

Generates investor-ready slide decks from pitch packs.
"""

import re
from pathlib import Path
from typing import Optional

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RgbColor

from ..types import PitchPack


# =============================================================================
# Theme Definitions
# =============================================================================

THEMES = {
    "minimal": {
        "title_color": RgbColor(0x1a, 0x1a, 0x2e),    # Dark blue
        "text_color": RgbColor(0x33, 0x33, 0x33),      # Dark gray
        "accent_color": RgbColor(0x00, 0x7a, 0xcc),    # Blue
        "bg_color": RgbColor(0xff, 0xff, 0xff),        # White
        "title_size": Pt(44),
        "subtitle_size": Pt(24),
        "body_size": Pt(18),
        "font": "Arial",
    },
    "bold": {
        "title_color": RgbColor(0xff, 0xff, 0xff),     # White
        "text_color": RgbColor(0xee, 0xee, 0xee),      # Light gray
        "accent_color": RgbColor(0xff, 0x6b, 0x35),    # Orange
        "bg_color": RgbColor(0x1a, 0x1a, 0x2e),        # Dark blue
        "title_size": Pt(48),
        "subtitle_size": Pt(28),
        "body_size": Pt(20),
        "font": "Arial Black",
    },
    "corporate": {
        "title_color": RgbColor(0x2c, 0x3e, 0x50),     # Navy
        "text_color": RgbColor(0x34, 0x49, 0x5e),      # Dark slate
        "accent_color": RgbColor(0x27, 0xae, 0x60),    # Green
        "bg_color": RgbColor(0xf8, 0xf9, 0xfa),        # Off-white
        "title_size": Pt(40),
        "subtitle_size": Pt(22),
        "body_size": Pt(16),
        "font": "Calibri",
    },
}


# =============================================================================
# Markdown Parsing Utilities
# =============================================================================

def extract_section(content: str, header: str) -> str:
    """Extract content under a markdown header."""
    pattern = rf"^(#{{1,3}})\s+{re.escape(header)}\s*$"
    match = re.search(pattern, content, re.MULTILINE | re.IGNORECASE)
    if not match:
        return ""
    level = len(match.group(1))
    start = match.end()
    next_header = re.compile(rf"^#{{{1},{level}}}\s+", re.MULTILINE)
    next_match = next_header.search(content, start)
    end = next_match.start() if next_match else len(content)
    return content[start:end].strip()


def extract_bullets(text: str) -> list[str]:
    """Extract bullet points from text."""
    bullets = []
    for line in text.split("\n"):
        line = line.strip()
        if line.startswith("- ") or line.startswith("* "):
            bullets.append(line[2:].strip())
    return bullets


def extract_first_paragraph(text: str) -> str:
    """Extract the first non-empty paragraph."""
    for line in text.split("\n"):
        line = line.strip()
        if line and not line.startswith("#") and not line.startswith("-"):
            return line
    return text.split("\n")[0] if text else ""


# =============================================================================
# Slide Generation
# =============================================================================

class DeckGenerator:
    """Generates PPTX pitch decks from pitch packs."""

    def __init__(self, theme: str = "minimal"):
        """
        Initialize the deck generator.

        Args:
            theme: Theme name (minimal, bold, corporate)
        """
        if theme not in THEMES:
            raise ValueError(f"Unknown theme: {theme}. Options: {list(THEMES.keys())}")

        self.theme = THEMES[theme]
        self.prs = Presentation()

        # Set slide dimensions (16:9)
        self.prs.slide_width = Inches(13.333)
        self.prs.slide_height = Inches(7.5)

    def generate(self, pack: PitchPack, output_path: Path) -> None:
        """
        Generate a pitch deck from a pack.

        Args:
            pack: The pitch pack to convert
            output_path: Path to save the PPTX file
        """
        pitch = pack.get_file_content("PITCH_ONE_PAGER.md")
        spec = pack.get_file_content("SLICE_SPEC.md")
        graph = pack.get_file_content("ACT1_LEVEL_GRAPH.md")
        tickets = pack.get_file_content("BUILD_TICKETS.md")
        playtest = pack.get_file_content("PLAYTEST_SCRIPT.md")

        # Extract key content
        hook = extract_section(pitch, "Hook (1 sentence)")
        fantasy = extract_section(pitch, "Player Fantasy")
        core_loop = extract_section(pitch, "Core Loop (10-15 min slice)")
        differentiators = extract_section(pitch, "Differentiators")
        platform = extract_section(pitch, "Target Platform")
        comparables = extract_section(pitch, "Comparables + Why We Win")
        guardrails = extract_section(pitch, "Scope Guardrails")

        slice_goal = extract_section(spec, "Slice Goal")
        pressure = extract_section(spec, "Pressure System (one)")
        progress = extract_section(spec, "Progress Metric (one)")

        locations = extract_section(graph, "Locations (6-10)")

        # Generate slides
        self._add_title_slide(pack.name, hook)
        self._add_hook_slide(hook, fantasy)
        self._add_core_loop_slide(core_loop)
        self._add_differentiators_slide(differentiators)
        self._add_comparables_slide(comparables)
        self._add_slice_goal_slide(slice_goal, pressure, progress)
        self._add_level_overview_slide(locations)
        self._add_scope_slide(guardrails)
        self._add_timeline_slide(tickets)
        self._add_next_steps_slide()

        # Save
        self.prs.save(str(output_path))

    def _add_title_slide(self, title: str, tagline: str) -> None:
        """Add title slide."""
        slide_layout = self.prs.slide_layouts[6]  # Blank
        slide = self.prs.slides.add_slide(slide_layout)

        # Title
        title_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(2.5), Inches(12.333), Inches(1.5)
        )
        title_frame = title_box.text_frame
        title_para = title_frame.paragraphs[0]
        title_para.text = title.replace("_", " ").title()
        title_para.font.size = self.theme["title_size"]
        title_para.font.name = self.theme["font"]
        title_para.font.bold = True
        title_para.font.color.rgb = self.theme["title_color"]
        title_para.alignment = PP_ALIGN.CENTER

        # Tagline
        if tagline:
            tag_box = slide.shapes.add_textbox(
                Inches(1), Inches(4.2), Inches(11.333), Inches(1)
            )
            tag_frame = tag_box.text_frame
            tag_para = tag_frame.paragraphs[0]
            tag_para.text = extract_first_paragraph(tagline)
            tag_para.font.size = self.theme["subtitle_size"]
            tag_para.font.name = self.theme["font"]
            tag_para.font.color.rgb = self.theme["text_color"]
            tag_para.font.italic = True
            tag_para.alignment = PP_ALIGN.CENTER

    def _add_hook_slide(self, hook: str, fantasy: str) -> None:
        """Add the hook slide."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])

        # Section header
        self._add_section_header(slide, "The Hook")

        # Hook text
        hook_box = slide.shapes.add_textbox(
            Inches(1), Inches(2), Inches(11.333), Inches(2)
        )
        hook_frame = hook_box.text_frame
        hook_frame.word_wrap = True
        hook_para = hook_frame.paragraphs[0]
        hook_para.text = f'"{extract_first_paragraph(hook)}"'
        hook_para.font.size = Pt(28)
        hook_para.font.name = self.theme["font"]
        hook_para.font.color.rgb = self.theme["title_color"]
        hook_para.font.italic = True
        hook_para.alignment = PP_ALIGN.CENTER

        # Fantasy
        if fantasy:
            fan_box = slide.shapes.add_textbox(
                Inches(1), Inches(4.5), Inches(11.333), Inches(1.5)
            )
            fan_frame = fan_box.text_frame
            fan_frame.word_wrap = True
            fan_para = fan_frame.paragraphs[0]
            fan_para.text = extract_first_paragraph(fantasy)
            fan_para.font.size = self.theme["body_size"]
            fan_para.font.name = self.theme["font"]
            fan_para.font.color.rgb = self.theme["text_color"]
            fan_para.alignment = PP_ALIGN.CENTER

    def _add_core_loop_slide(self, core_loop: str) -> None:
        """Add core loop slide."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._add_section_header(slide, "Core Loop")

        bullets = extract_bullets(core_loop) or [core_loop]
        self._add_bullet_list(slide, bullets, top=Inches(2))

    def _add_differentiators_slide(self, differentiators: str) -> None:
        """Add differentiators slide."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._add_section_header(slide, "What Makes This Different")

        bullets = extract_bullets(differentiators) or [differentiators]
        self._add_bullet_list(slide, bullets, top=Inches(2))

    def _add_comparables_slide(self, comparables: str) -> None:
        """Add comparables slide."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._add_section_header(slide, "Comparables")

        text = extract_first_paragraph(comparables) or comparables
        self._add_body_text(slide, text, top=Inches(2.5))

    def _add_slice_goal_slide(self, goal: str, pressure: str, progress: str) -> None:
        """Add vertical slice goal slide."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._add_section_header(slide, "Vertical Slice Goal")

        # Goal
        self._add_body_text(slide, extract_first_paragraph(goal), top=Inches(2))

        # Two columns for pressure/progress
        pressure_text = f"Pressure: {extract_first_paragraph(pressure)}"
        progress_text = f"Progress: {extract_first_paragraph(progress)}"

        self._add_body_text(slide, pressure_text, top=Inches(4), left=Inches(1), width=Inches(5.5))
        self._add_body_text(slide, progress_text, top=Inches(4), left=Inches(7), width=Inches(5.5))

    def _add_level_overview_slide(self, locations: str) -> None:
        """Add level overview slide."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._add_section_header(slide, "Level Overview")

        # Extract location names
        loc_pattern = r"\*\*([^*]+)\*\*"
        locs = re.findall(loc_pattern, locations)
        if not locs:
            locs = [line.strip() for line in locations.split("\n") if line.strip().startswith("L")]

        if locs:
            self._add_bullet_list(slide, locs[:8], top=Inches(2))  # Max 8 for space

    def _add_scope_slide(self, guardrails: str) -> None:
        """Add scope guardrails slide."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._add_section_header(slide, "Scope Guardrails")

        bullets = extract_bullets(guardrails) or [guardrails]
        self._add_bullet_list(slide, bullets, top=Inches(2))

    def _add_timeline_slide(self, tickets: str) -> None:
        """Add development timeline slide."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._add_section_header(slide, "Development Phases")

        # Extract ticket titles
        ticket_pattern = r"##\s+(T\d+\s*-\s*[^\n]+)"
        tickets_list = re.findall(ticket_pattern, tickets)

        if tickets_list:
            self._add_bullet_list(slide, tickets_list, top=Inches(2))

    def _add_next_steps_slide(self) -> None:
        """Add next steps / ask slide."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._add_section_header(slide, "Next Steps")

        steps = [
            "Review and refine pitch pack documentation",
            "Allocate development resources",
            "Begin T01: Slice Skeleton implementation",
            "Schedule first playtest milestone",
        ]

        self._add_bullet_list(slide, steps, top=Inches(2.5))

    # =========================================================================
    # Helper Methods
    # =========================================================================

    def _add_section_header(self, slide, text: str) -> None:
        """Add a section header to a slide."""
        header_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(0.5), Inches(12.333), Inches(1)
        )
        header_frame = header_box.text_frame
        header_para = header_frame.paragraphs[0]
        header_para.text = text
        header_para.font.size = self.theme["title_size"]
        header_para.font.name = self.theme["font"]
        header_para.font.bold = True
        header_para.font.color.rgb = self.theme["accent_color"]

    def _add_bullet_list(
        self,
        slide,
        items: list[str],
        top: Inches = Inches(2),
        left: Inches = Inches(1),
        width: Inches = Inches(11.333),
    ) -> None:
        """Add a bullet list to a slide."""
        height = Inches(len(items) * 0.6 + 0.5)
        text_box = slide.shapes.add_textbox(left, top, width, height)
        text_frame = text_box.text_frame
        text_frame.word_wrap = True

        for i, item in enumerate(items):
            if i == 0:
                para = text_frame.paragraphs[0]
            else:
                para = text_frame.add_paragraph()

            para.text = f"• {item}"
            para.font.size = self.theme["body_size"]
            para.font.name = self.theme["font"]
            para.font.color.rgb = self.theme["text_color"]
            para.space_after = Pt(12)

    def _add_body_text(
        self,
        slide,
        text: str,
        top: Inches = Inches(2),
        left: Inches = Inches(1),
        width: Inches = Inches(11.333),
    ) -> None:
        """Add body text to a slide."""
        text_box = slide.shapes.add_textbox(left, top, width, Inches(2))
        text_frame = text_box.text_frame
        text_frame.word_wrap = True
        para = text_frame.paragraphs[0]
        para.text = text
        para.font.size = self.theme["body_size"]
        para.font.name = self.theme["font"]
        para.font.color.rgb = self.theme["text_color"]


def generate_deck(
    pack_path: Path,
    output_path: str,
    theme: str = "minimal",
) -> None:
    """
    Generate a PPTX pitch deck from a pack.

    Args:
        pack_path: Path to the pitch pack directory
        output_path: Path to save the PPTX file
        theme: Theme name (minimal, bold, corporate)
    """
    pack = PitchPack.load(pack_path)
    generator = DeckGenerator(theme=theme)
    generator.generate(pack, Path(output_path))
