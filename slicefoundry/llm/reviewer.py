"""
LLM-powered pitch pack reviewer.

Provides intelligent feedback on pitch packs beyond rule-based scoring.
"""

from pathlib import Path
from typing import Optional

from .client import LLMClient
from ..types import PitchPack, REQUIRED_FILES


REVIEW_SYSTEM_PROMPT = """You are an expert game design reviewer specializing in vertical slice prototypes.

Your task is to review pitch pack documentation and provide actionable feedback.

Focus on:
1. **Clarity**: Is the core concept and loop crystal clear?
2. **Consistency**: Do all documents tell the same story? Any contradictions?
3. **Buildability**: Could a developer implement this? Are there gaps?
4. **Scope Discipline**: Any feature creep? Are forbidden mechanics excluded?
5. **Playtestability**: Is the playtest script actually runnable?

Be specific with feedback:
- Reference exact sections and lines when pointing out issues
- Suggest concrete improvements, not vague advice
- Prioritize actionable items over minor polish

Format your review as Markdown with clear sections."""


REVIEW_PROMPT_TEMPLATE = """# Pitch Pack Review Request

Please review the following pitch pack for a game called "{pack_name}".

## Files to Review

{file_contents}

## Review Focus Areas

1. **Cross-file Consistency**
   - Does the core loop in PITCH_ONE_PAGER match what's in SLICE_SPEC?
   - Do the locations in ACT1_LEVEL_GRAPH support the playtest flow?
   - Are BUILD_TICKETS implementing what's specified?

2. **Missing Elements**
   - Any sections that are too vague or incomplete?
   - Missing connections between documents?

3. **Scope Issues**
   - Any forbidden mechanics slipping in?
   - Scope creep beyond a 10-15 minute slice?

4. **Implementation Gaps**
   - Could a developer actually build from these specs?
   - Any missing technical details?

5. **Playtest Readiness**
   - Is the playtest script actually runnable?
   - Are success criteria measurable?

## Output Format

Provide your review in this format:

### Summary
[1-2 sentence overall assessment]

### Strengths
- [What's working well]

### Critical Issues (Must Fix)
- [Issues that would block implementation]

### Improvements (Should Fix)
- [Issues that would improve quality]

### Suggestions (Nice to Have)
- [Polish and enhancement ideas]

### Consistency Check
[Note any contradictions between files]

### Ready for Implementation?
[Yes/No with brief justification]"""


class Reviewer:
    """
    Provides LLM-powered review of pitch packs.

    Goes beyond rule-based scoring to identify:
    - Cross-file inconsistencies
    - Missing context or details
    - Implementation gaps
    - Scope issues
    """

    def __init__(
        self,
        client: LLMClient,
        max_tokens: int = 4096,
        temperature: float = 0.3,  # Lower for more focused analysis
    ):
        """
        Initialize the reviewer.

        Args:
            client: LLM client for review generation
            max_tokens: Max tokens for review output
            temperature: Sampling temperature (lower = more focused)
        """
        self.client = client
        self.max_tokens = max_tokens
        self.temperature = temperature

    def review(self, pack_path: Path) -> str:
        """
        Review a pitch pack and return detailed feedback.

        Args:
            pack_path: Path to the pack directory

        Returns:
            Markdown-formatted review
        """
        pack = PitchPack.load(pack_path)

        # Build file contents section
        file_contents = []
        for filename in REQUIRED_FILES:
            content = pack.get_file_content(filename)
            if content:
                file_contents.append(f"### {filename}\n```markdown\n{content}\n```")
            else:
                file_contents.append(f"### {filename}\n*[FILE MISSING]*")

        # Build the prompt
        prompt = REVIEW_PROMPT_TEMPLATE.format(
            pack_name=pack.name,
            file_contents="\n\n".join(file_contents),
        )

        # Generate the review
        result = self.client.generate(
            prompt=prompt,
            system=REVIEW_SYSTEM_PROMPT,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
        )

        return result.text

    def quick_check(self, pack_path: Path) -> dict:
        """
        Perform a quick consistency check.

        Returns a structured dict instead of full Markdown review.
        Useful for programmatic checks.

        Args:
            pack_path: Path to the pack directory

        Returns:
            Dict with issues, is_consistent, and summary
        """
        pack = PitchPack.load(pack_path)

        quick_prompt = f"""Analyze this pitch pack for consistency issues ONLY.

{pack.all_content()}

Return a JSON object with:
- "is_consistent": boolean
- "issues": list of specific inconsistency strings
- "summary": one-sentence summary

ONLY return the JSON, no other text."""

        result = self.client.generate(
            prompt=quick_prompt,
            system="You are a consistency checker. Return only valid JSON.",
            max_tokens=1024,
            temperature=0.1,
        )

        # Parse the JSON response
        import json
        try:
            # Try to extract JSON from the response
            text = result.text.strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            return json.loads(text)
        except json.JSONDecodeError:
            # Return a fallback structure
            return {
                "is_consistent": True,
                "issues": [],
                "summary": "Unable to parse consistency check",
                "raw_response": result.text,
            }

    def suggest_improvements(
        self,
        pack_path: Path,
        focus_area: Optional[str] = None,
    ) -> str:
        """
        Get targeted improvement suggestions for a specific area.

        Args:
            pack_path: Path to the pack directory
            focus_area: Optional focus (e.g., "core loop", "playtest", "build tickets")

        Returns:
            Markdown-formatted suggestions
        """
        pack = PitchPack.load(pack_path)

        focus_prompt = ""
        if focus_area:
            focus_prompt = f"\n\nFocus specifically on: {focus_area}"

        prompt = f"""Review this pitch pack and suggest specific improvements.{focus_prompt}

{pack.all_content()}

For each suggestion:
1. Quote the relevant text
2. Explain the issue
3. Provide rewritten/improved version

Format as a numbered list of suggestions."""

        result = self.client.generate(
            prompt=prompt,
            system=REVIEW_SYSTEM_PROMPT,
            max_tokens=self.max_tokens,
            temperature=0.5,
        )

        return result.text
