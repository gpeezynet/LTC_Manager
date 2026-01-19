"""
LLM-powered pitch pack drafter.

Generates complete pitch packs from game idea files.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from jinja2 import Environment, FileSystemLoader

from .client import LLMClient, GenerationResult
from ..types import REQUIRED_FILES


@dataclass
class DraftResult:
    """Result of drafting a pitch pack."""

    files: dict[str, str]  # filename -> content
    total_tokens: int
    actual_cost: float
    output_path: Optional[Path] = None


@dataclass
class FileGeneration:
    """Tracks generation of a single file."""

    filename: str
    content: str
    input_tokens: int
    output_tokens: int


class Drafter:
    """
    Generates complete pitch packs from game ideas using LLM.

    The drafter:
    1. Loads the idea file
    2. Generates each required file in sequence
    3. Uses previous file context for consistency
    4. Writes the complete pack to output directory
    """

    # Generation order - each file can reference previous ones
    FILE_ORDER = [
        "PITCH_ONE_PAGER.md",
        "SLICE_SPEC.md",
        "ACT1_LEVEL_GRAPH.md",
        "BUILD_TICKETS.md",
        "PLAYTEST_SCRIPT.md",
    ]

    # Template file mapping
    TEMPLATE_MAP = {
        "PITCH_ONE_PAGER.md": "pitch_one_pager.j2",
        "SLICE_SPEC.md": "slice_spec.j2",
        "ACT1_LEVEL_GRAPH.md": "level_graph.j2",
        "BUILD_TICKETS.md": "build_tickets.j2",
        "PLAYTEST_SCRIPT.md": "playtest_script.j2",
    }

    def __init__(
        self,
        client: LLMClient,
        max_tokens: int = 4096,
        temperature: float = 0.7,
    ):
        """
        Initialize the drafter.

        Args:
            client: LLM client for generation
            max_tokens: Max tokens per file generation
            temperature: Sampling temperature
        """
        self.client = client
        self.max_tokens = max_tokens
        self.temperature = temperature

        # Load Jinja2 environment for prompt templates
        template_dir = Path(__file__).parent / "prompts"
        self.jinja_env = Environment(
            loader=FileSystemLoader(template_dir),
            trim_blocks=True,
            lstrip_blocks=True,
        )

        # Load system prompt
        self.system_prompt = self.jinja_env.get_template("system.j2").render()

    def draft(
        self,
        idea: str,
        output_dir: Path,
        on_progress: Optional[callable] = None,
    ) -> DraftResult:
        """
        Generate a complete pitch pack from an idea.

        Args:
            idea: The game idea text
            output_dir: Directory to write the pack
            on_progress: Optional callback(filename, content) for progress updates

        Returns:
            DraftResult with all generated files and usage stats
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        generated_files: dict[str, str] = {}
        total_input_tokens = 0
        total_output_tokens = 0

        # Context that builds up as we generate files
        context = {
            "idea": idea,
            "pitch_summary": "",
            "slice_summary": "",
            "level_summary": "",
        }

        for filename in self.FILE_ORDER:
            # Build the prompt from template
            template_name = self.TEMPLATE_MAP[filename]
            template = self.jinja_env.get_template(template_name)
            prompt = template.render(**context)

            # Generate the file
            result = self.client.generate(
                prompt=prompt,
                system=self.system_prompt,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
            )

            content = self._clean_output(result.text)
            generated_files[filename] = content

            # Update token counts
            total_input_tokens += result.input_tokens
            total_output_tokens += result.output_tokens

            # Update context for next file
            if filename == "PITCH_ONE_PAGER.md":
                context["pitch_summary"] = self._extract_summary(content)
            elif filename == "SLICE_SPEC.md":
                context["slice_summary"] = self._extract_summary(content)
            elif filename == "ACT1_LEVEL_GRAPH.md":
                context["level_summary"] = self._extract_summary(content)

            # Write file immediately
            file_path = output_dir / filename
            file_path.write_text(content, encoding="utf-8")

            # Progress callback
            if on_progress:
                on_progress(filename, content)

        # Calculate cost
        actual_cost = self.client.estimate_cost(total_input_tokens, total_output_tokens)

        return DraftResult(
            files=generated_files,
            total_tokens=total_input_tokens + total_output_tokens,
            actual_cost=actual_cost,
            output_path=output_dir,
        )

    def preview_prompts(self, idea: str) -> dict[str, str]:
        """
        Preview the prompts that would be sent without calling the API.

        Args:
            idea: The game idea text

        Returns:
            Dict of filename -> prompt content
        """
        prompts = {}
        context = {
            "idea": idea,
            "pitch_summary": "[Generated from PITCH_ONE_PAGER.md]",
            "slice_summary": "[Generated from SLICE_SPEC.md]",
            "level_summary": "[Generated from ACT1_LEVEL_GRAPH.md]",
        }

        for filename in self.FILE_ORDER:
            template_name = self.TEMPLATE_MAP[filename]
            template = self.jinja_env.get_template(template_name)
            prompts[filename] = template.render(**context)

        return prompts

    def estimate_cost(self, idea: str) -> float:
        """
        Estimate the cost of generating a pack.

        Args:
            idea: The game idea text

        Returns:
            Estimated cost in USD
        """
        # Get prompts to estimate input tokens
        prompts = self.preview_prompts(idea)

        total_input = sum(
            self.client.estimate_tokens(prompt)
            for prompt in prompts.values()
        )

        # Add system prompt tokens
        total_input += self.client.estimate_tokens(self.system_prompt) * len(prompts)

        # Estimate output tokens (roughly 1000-1500 per file)
        estimated_output = len(prompts) * 1200

        return self.client.estimate_cost(total_input, estimated_output)

    def _clean_output(self, text: str) -> str:
        """Clean up LLM output."""
        # Remove markdown code fences if present
        text = text.strip()

        if text.startswith("```markdown"):
            text = text[len("```markdown"):].strip()
        elif text.startswith("```md"):
            text = text[len("```md"):].strip()
        elif text.startswith("```"):
            text = text[3:].strip()

        if text.endswith("```"):
            text = text[:-3].strip()

        return text

    def _extract_summary(self, content: str, max_lines: int = 30) -> str:
        """Extract a summary of a file for context."""
        lines = content.split("\n")[:max_lines]
        return "\n".join(lines)
