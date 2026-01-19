"""
Scoring rules for SliceFoundry pitch packs.

Each rule produces LineFeedback objects with specific line references.
"""

import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional

from ..types import LineFeedback, PitchPack, Severity, FORBIDDEN_KEYWORDS


# =============================================================================
# Base Rule
# =============================================================================

@dataclass
class RuleResult:
    """Result of applying a scoring rule."""

    points_earned: int
    max_points: int
    feedback: list[LineFeedback]


class ScoringRule(ABC):
    """Base class for scoring rules."""

    rule_id: str
    max_points: int
    description: str

    @abstractmethod
    def evaluate(self, pack: PitchPack) -> RuleResult:
        """
        Evaluate this rule against a pack.

        Returns:
            RuleResult with points and feedback
        """
        pass


# =============================================================================
# Text Analysis Utilities
# =============================================================================

def find_line_number(content: str, search_text: str, start_after: int = 0) -> int:
    """Find the line number containing the search text."""
    lines = content.split("\n")
    for i, line in enumerate(lines[start_after:], start=start_after + 1):
        if search_text.lower() in line.lower():
            return i
    return 1  # Default to line 1 if not found


def find_section(content: str, header: str) -> tuple[int, int, str]:
    """
    Find a markdown section by header.

    Returns:
        Tuple of (start_line, end_line, section_content)
    """
    lines = content.split("\n")
    pattern = rf"^(#{{1,3}})\s+{re.escape(header)}\s*$"

    start_line = 0
    level = 0

    for i, line in enumerate(lines):
        match = re.match(pattern, line, re.IGNORECASE)
        if match:
            start_line = i + 1  # 1-indexed
            level = len(match.group(1))
            break

    if start_line == 0:
        return (0, 0, "")

    # Find end of section
    end_line = len(lines)
    next_header = re.compile(rf"^#{{{1},{level}}}\s+", re.MULTILINE)

    for i, line in enumerate(lines[start_line:], start=start_line):
        if next_header.match(line):
            end_line = i
            break

    section_content = "\n".join(lines[start_line:end_line])
    return (start_line, end_line, section_content.strip())


def count_words(text: str) -> int:
    """Count words in text."""
    return len(text.split())


def has_todo(content: str) -> Optional[int]:
    """Check for TODO markers and return line number if found."""
    lines = content.split("\n")
    for i, line in enumerate(lines, 1):
        if "TODO" in line:
            return i
    return None


# =============================================================================
# Clarity Rules
# =============================================================================

class ClarityRules:
    """Rules for evaluating slice clarity (25 points)."""

    @staticmethod
    def check_hook(pack: PitchPack) -> RuleResult:
        """Check hook quality (5 points)."""
        feedback = []
        points = 5
        content = pack.get_file_content("PITCH_ONE_PAGER.md")

        start_line, end_line, hook = find_section(content, "Hook (1 sentence)")

        if not hook:
            feedback.append(LineFeedback(
                file="PITCH_ONE_PAGER.md",
                line=1,
                severity=Severity.ERROR,
                rule_id="clarity-missing-hook",
                message="Hook section is missing",
                fix_hint="Add a '## Hook (1 sentence)' section with a punchy one-liner",
            ))
            return RuleResult(0, 5, feedback)

        todo_line = has_todo(hook)
        if todo_line:
            feedback.append(LineFeedback(
                file="PITCH_ONE_PAGER.md",
                line=start_line + todo_line - 1,
                severity=Severity.ERROR,
                rule_id="clarity-hook-incomplete",
                message="Hook contains TODO marker",
                fix_hint="Complete the hook with the core tension/action",
            ))
            points -= 3

        word_count = count_words(hook)
        if word_count > 30:
            feedback.append(LineFeedback(
                file="PITCH_ONE_PAGER.md",
                line=start_line,
                severity=Severity.WARNING,
                rule_id="clarity-hook-too-long",
                message=f"Hook is {word_count} words (max 30)",
                fix_hint="Condense to a single punchy sentence under 30 words",
            ))
            points -= 2

        if word_count < 5:
            feedback.append(LineFeedback(
                file="PITCH_ONE_PAGER.md",
                line=start_line,
                severity=Severity.WARNING,
                rule_id="clarity-hook-too-short",
                message="Hook is too brief to convey the core concept",
                fix_hint="Expand to include the core tension or player action",
            ))
            points -= 1

        return RuleResult(max(0, points), 5, feedback)

    @staticmethod
    def check_slice_goal(pack: PitchPack) -> RuleResult:
        """Check slice goal definition (5 points)."""
        feedback = []
        points = 5
        content = pack.get_file_content("SLICE_SPEC.md")

        start_line, end_line, goal = find_section(content, "Slice Goal")

        if not goal:
            feedback.append(LineFeedback(
                file="SLICE_SPEC.md",
                line=1,
                severity=Severity.ERROR,
                rule_id="clarity-missing-goal",
                message="Slice Goal section is missing",
                fix_hint="Add a '## Slice Goal' section stating what the slice proves",
            ))
            return RuleResult(0, 5, feedback)

        todo_line = has_todo(goal)
        if todo_line:
            feedback.append(LineFeedback(
                file="SLICE_SPEC.md",
                line=start_line + todo_line - 1,
                severity=Severity.ERROR,
                rule_id="clarity-goal-incomplete",
                message="Slice Goal contains TODO marker",
                fix_hint="Define what the vertical slice demonstrates",
            ))
            points -= 3

        # Check for vague language
        vague_words = ["something", "stuff", "things", "maybe", "probably", "etc"]
        for word in vague_words:
            if word in goal.lower():
                line = find_line_number(goal, word) + start_line - 1
                feedback.append(LineFeedback(
                    file="SLICE_SPEC.md",
                    line=line,
                    severity=Severity.SUGGESTION,
                    rule_id="clarity-goal-vague",
                    message=f"Vague language '{word}' weakens the goal",
                    fix_hint="Use specific, concrete language",
                ))
                points -= 1
                break

        return RuleResult(max(0, points), 5, feedback)

    @staticmethod
    def check_start_end(pack: PitchPack) -> RuleResult:
        """Check start/end clarity (5 points)."""
        feedback = []
        points = 5
        content = pack.get_file_content("SLICE_SPEC.md")

        start_line, end_line, section = find_section(content, "Start / End")

        if not section:
            feedback.append(LineFeedback(
                file="SLICE_SPEC.md",
                line=1,
                severity=Severity.ERROR,
                rule_id="clarity-missing-startend",
                message="Start / End section is missing",
                fix_hint="Add a '## Start / End' section with explicit boundaries",
            ))
            return RuleResult(0, 5, feedback)

        if "- Start:" not in section and "- start:" not in section.lower():
            feedback.append(LineFeedback(
                file="SLICE_SPEC.md",
                line=start_line,
                severity=Severity.WARNING,
                rule_id="clarity-missing-start",
                message="Missing explicit '- Start:' line",
                fix_hint="Add '- Start: [location/state]' to define the beginning",
            ))
            points -= 2

        if "- End:" not in section and "- end:" not in section.lower():
            feedback.append(LineFeedback(
                file="SLICE_SPEC.md",
                line=start_line,
                severity=Severity.WARNING,
                rule_id="clarity-missing-end",
                message="Missing explicit '- End:' line",
                fix_hint="Add '- End: [location/state]' to define completion",
            ))
            points -= 2

        todo_line = has_todo(section)
        if todo_line:
            feedback.append(LineFeedback(
                file="SLICE_SPEC.md",
                line=start_line + todo_line - 1,
                severity=Severity.WARNING,
                rule_id="clarity-startend-incomplete",
                message="Start/End section contains TODO",
            ))
            points -= 1

        return RuleResult(max(0, points), 5, feedback)

    @staticmethod
    def check_objectives(pack: PitchPack) -> RuleResult:
        """Check player objectives (5 points)."""
        feedback = []
        points = 5
        content = pack.get_file_content("SLICE_SPEC.md")

        start_line, end_line, objectives = find_section(content, "Objectives (Player-facing)")

        if not objectives:
            feedback.append(LineFeedback(
                file="SLICE_SPEC.md",
                line=1,
                severity=Severity.ERROR,
                rule_id="clarity-missing-objectives",
                message="Objectives section is missing",
                fix_hint="Add '## Objectives (Player-facing)' with clear player goals",
            ))
            return RuleResult(0, 5, feedback)

        todo_line = has_todo(objectives)
        if todo_line:
            feedback.append(LineFeedback(
                file="SLICE_SPEC.md",
                line=start_line + todo_line - 1,
                severity=Severity.ERROR,
                rule_id="clarity-objectives-incomplete",
                message="Objectives section contains TODO",
            ))
            points -= 3

        # Check for actionable language
        action_verbs = ["reach", "find", "collect", "deliver", "escape", "survive",
                        "repair", "rescue", "defeat", "complete", "unlock", "discover"]
        has_action = any(verb in objectives.lower() for verb in action_verbs)
        if not has_action:
            feedback.append(LineFeedback(
                file="SLICE_SPEC.md",
                line=start_line,
                severity=Severity.SUGGESTION,
                rule_id="clarity-objectives-passive",
                message="Objectives lack clear action verbs",
                fix_hint="Use verbs like 'reach', 'find', 'escape', 'collect'",
            ))
            points -= 1

        return RuleResult(max(0, points), 5, feedback)

    @staticmethod
    def check_core_loop_clarity(pack: PitchPack) -> RuleResult:
        """Check core loop is clearly defined (5 points)."""
        feedback = []
        points = 5
        content = pack.get_file_content("PITCH_ONE_PAGER.md")

        start_line, end_line, loop = find_section(content, "Core Loop (10-15 min slice)")

        if not loop:
            feedback.append(LineFeedback(
                file="PITCH_ONE_PAGER.md",
                line=1,
                severity=Severity.ERROR,
                rule_id="clarity-missing-loop",
                message="Core Loop section is missing",
                fix_hint="Add '## Core Loop (10-15 min slice)' describing the repeatable cycle",
            ))
            return RuleResult(0, 5, feedback)

        todo_line = has_todo(loop)
        if todo_line:
            feedback.append(LineFeedback(
                file="PITCH_ONE_PAGER.md",
                line=start_line + todo_line - 1,
                severity=Severity.ERROR,
                rule_id="clarity-loop-incomplete",
                message="Core Loop contains TODO marker",
            ))
            points -= 3

        # Check for action verbs
        action_verbs = ["run", "jump", "shoot", "collect", "deliver", "traverse",
                        "interact", "open", "pick", "choose", "reach", "use", "move",
                        "explore", "escape", "solve", "find", "build", "defend", "attack"]
        if not any(verb in loop.lower() for verb in action_verbs):
            feedback.append(LineFeedback(
                file="PITCH_ONE_PAGER.md",
                line=start_line,
                severity=Severity.WARNING,
                rule_id="clarity-loop-no-action",
                message="Core loop lacks clear action verbs",
                fix_hint="Describe what the player physically does (run, collect, solve, etc.)",
            ))
            points -= 2

        return RuleResult(max(0, points), 5, feedback)


# =============================================================================
# Completeness Rules
# =============================================================================

class CompletenessRules:
    """Rules for evaluating completeness (20 points)."""

    @staticmethod
    def check_required_files(pack: PitchPack) -> RuleResult:
        """Check all required files exist (5 points)."""
        feedback = []
        points = 5
        missing = pack.missing_required_files()

        for filename in missing:
            feedback.append(LineFeedback(
                file=filename,
                line=1,
                severity=Severity.ERROR,
                rule_id="complete-missing-file",
                message=f"Required file is missing: {filename}",
                fix_hint=f"Create {filename} from the template",
            ))
            points -= 1

        return RuleResult(max(0, points), 5, feedback)

    @staticmethod
    def check_pressure_system(pack: PitchPack) -> RuleResult:
        """Check pressure system is defined (5 points)."""
        feedback = []
        points = 5
        content = pack.get_file_content("SLICE_SPEC.md")

        start_line, end_line, pressure = find_section(content, "Pressure System (one)")

        if not pressure:
            feedback.append(LineFeedback(
                file="SLICE_SPEC.md",
                line=1,
                severity=Severity.ERROR,
                rule_id="complete-missing-pressure",
                message="Pressure System section is missing",
                fix_hint="Add '## Pressure System (one)' with a single pressure mechanic",
            ))
            return RuleResult(0, 5, feedback)

        todo_line = has_todo(pressure)
        if todo_line:
            feedback.append(LineFeedback(
                file="SLICE_SPEC.md",
                line=start_line + todo_line - 1,
                severity=Severity.ERROR,
                rule_id="complete-pressure-incomplete",
                message="Pressure System contains TODO",
            ))
            points -= 3

        return RuleResult(max(0, points), 5, feedback)

    @staticmethod
    def check_progress_metric(pack: PitchPack) -> RuleResult:
        """Check progress metric is defined (5 points)."""
        feedback = []
        points = 5
        content = pack.get_file_content("SLICE_SPEC.md")

        start_line, end_line, progress = find_section(content, "Progress Metric (one)")

        if not progress:
            feedback.append(LineFeedback(
                file="SLICE_SPEC.md",
                line=1,
                severity=Severity.ERROR,
                rule_id="complete-missing-progress",
                message="Progress Metric section is missing",
                fix_hint="Add '## Progress Metric (one)' with a single countable indicator",
            ))
            return RuleResult(0, 5, feedback)

        todo_line = has_todo(progress)
        if todo_line:
            feedback.append(LineFeedback(
                file="SLICE_SPEC.md",
                line=start_line + todo_line - 1,
                severity=Severity.ERROR,
                rule_id="complete-progress-incomplete",
                message="Progress Metric contains TODO",
            ))
            points -= 3

        return RuleResult(max(0, points), 5, feedback)

    @staticmethod
    def check_fail_states(pack: PitchPack) -> RuleResult:
        """Check fail states are defined (5 points)."""
        feedback = []
        points = 5
        content = pack.get_file_content("SLICE_SPEC.md")

        start_line, end_line, fail = find_section(content, "Fail States")

        if not fail:
            feedback.append(LineFeedback(
                file="SLICE_SPEC.md",
                line=1,
                severity=Severity.ERROR,
                rule_id="complete-missing-fail",
                message="Fail States section is missing",
                fix_hint="Add '## Fail States' with at least one failure condition",
            ))
            return RuleResult(0, 5, feedback)

        todo_line = has_todo(fail)
        if todo_line:
            feedback.append(LineFeedback(
                file="SLICE_SPEC.md",
                line=start_line + todo_line - 1,
                severity=Severity.WARNING,
                rule_id="complete-fail-incomplete",
                message="Fail States contains TODO",
            ))
            points -= 2

        return RuleResult(max(0, points), 5, feedback)


# =============================================================================
# Consistency Rules
# =============================================================================

class ConsistencyRules:
    """Rules for evaluating cross-file consistency (20 points)."""

    @staticmethod
    def check_forbidden_mechanics(pack: PitchPack) -> RuleResult:
        """Check for forbidden mechanics outside allowed contexts (10 points)."""
        feedback = []
        points = 10
        violations = []

        for filename, file in pack.files.items():
            if not file.exists:
                continue

            content = file.content
            lines = content.split("\n")
            section = None
            subsection = None

            for line_num, line in enumerate(lines, 1):
                stripped = line.strip()
                if stripped.startswith("## "):
                    section = stripped[3:].strip()
                    subsection = None
                elif stripped.startswith("### "):
                    subsection = stripped[4:].strip()

                # Ignore allowed contexts
                ignore_context = (
                    section == "Scope Guardrails"
                    or section == "What We Are NOT Doing"
                    or (section == "In / Out of Scope" and subsection == "Out")
                )

                if ignore_context:
                    continue

                lower_line = line.lower()
                for keyword in FORBIDDEN_KEYWORDS:
                    if keyword in lower_line:
                        # Check for negation (e.g., "no multiplayer")
                        no_pattern = re.compile(r"\bno\b", re.IGNORECASE)
                        keyword_idx = lower_line.find(keyword)
                        has_negation = any(
                            m.start() < keyword_idx
                            for m in no_pattern.finditer(line)
                        )

                        if not has_negation:
                            violations.append((filename, line_num, keyword))

        # Deduplicate and create feedback
        seen = set()
        for filename, line_num, keyword in violations:
            key = (filename, keyword)
            if key not in seen:
                seen.add(key)
                feedback.append(LineFeedback(
                    file=filename,
                    line=line_num,
                    severity=Severity.ERROR,
                    rule_id="consistency-forbidden-mechanic",
                    message=f"Forbidden mechanic '{keyword}' found",
                    fix_hint=f"Remove or move to 'Out of Scope' section",
                ))
                points -= 2

        return RuleResult(max(0, points), 10, feedback)

    @staticmethod
    def check_scope_guardrails(pack: PitchPack) -> RuleResult:
        """Check scope guardrails exist (5 points)."""
        feedback = []
        points = 5
        content = pack.get_file_content("PITCH_ONE_PAGER.md")

        start_line, end_line, guardrails = find_section(content, "Scope Guardrails")

        if not guardrails:
            feedback.append(LineFeedback(
                file="PITCH_ONE_PAGER.md",
                line=1,
                severity=Severity.ERROR,
                rule_id="consistency-missing-guardrails",
                message="Scope Guardrails section is missing",
                fix_hint="Add '## Scope Guardrails' listing what's explicitly excluded",
            ))
            return RuleResult(0, 5, feedback)

        todo_line = has_todo(guardrails)
        if todo_line:
            feedback.append(LineFeedback(
                file="PITCH_ONE_PAGER.md",
                line=start_line + todo_line - 1,
                severity=Severity.WARNING,
                rule_id="consistency-guardrails-incomplete",
                message="Scope Guardrails contains TODO",
            ))
            points -= 2

        return RuleResult(max(0, points), 5, feedback)

    @staticmethod
    def check_in_out_scope(pack: PitchPack) -> RuleResult:
        """Check In/Out of Scope section (5 points)."""
        feedback = []
        points = 5
        content = pack.get_file_content("SLICE_SPEC.md")

        start_line, end_line, scope = find_section(content, "In / Out of Scope")

        if not scope:
            feedback.append(LineFeedback(
                file="SLICE_SPEC.md",
                line=1,
                severity=Severity.ERROR,
                rule_id="consistency-missing-scope",
                message="In / Out of Scope section is missing",
                fix_hint="Add '## In / Out of Scope' with ### In and ### Out subsections",
            ))
            return RuleResult(0, 5, feedback)

        if "### In" not in content:
            feedback.append(LineFeedback(
                file="SLICE_SPEC.md",
                line=start_line,
                severity=Severity.WARNING,
                rule_id="consistency-missing-in-scope",
                message="Missing '### In' subsection",
            ))
            points -= 2

        if "### Out" not in content:
            feedback.append(LineFeedback(
                file="SLICE_SPEC.md",
                line=start_line,
                severity=Severity.WARNING,
                rule_id="consistency-missing-out-scope",
                message="Missing '### Out' subsection",
            ))
            points -= 2

        return RuleResult(max(0, points), 5, feedback)


# =============================================================================
# Buildability Rules
# =============================================================================

class BuildabilityRules:
    """Rules for evaluating buildability (20 points)."""

    @staticmethod
    def check_tickets(pack: PitchPack) -> RuleResult:
        """Check all 5 tickets exist (5 points)."""
        feedback = []
        points = 5
        content = pack.get_file_content("BUILD_TICKETS.md")

        required_tickets = ["T01", "T02", "T03", "T04", "T05"]
        for ticket in required_tickets:
            if f"## {ticket}" not in content:
                feedback.append(LineFeedback(
                    file="BUILD_TICKETS.md",
                    line=1,
                    severity=Severity.ERROR,
                    rule_id="build-missing-ticket",
                    message=f"Missing ticket {ticket}",
                    fix_hint=f"Add '## {ticket} - [Phase Name]' section",
                ))
                points -= 1

        return RuleResult(max(0, points), 5, feedback)

    @staticmethod
    def check_dod_blocks(pack: PitchPack) -> RuleResult:
        """Check DoD blocks exist with content (5 points)."""
        feedback = []
        points = 5
        content = pack.get_file_content("BUILD_TICKETS.md")
        lines = content.split("\n")

        # Find DoD blocks
        dod_count = content.count("**DoD**")
        if dod_count < 5:
            feedback.append(LineFeedback(
                file="BUILD_TICKETS.md",
                line=1,
                severity=Severity.WARNING,
                rule_id="build-missing-dod",
                message=f"Only {dod_count}/5 DoD blocks found",
                fix_hint="Each ticket needs a **DoD** section",
            ))
            points -= (5 - dod_count)

        # Check DoD content
        dod_pattern = re.compile(r"\*\*DoD\*\*\s*\n((?:[-*]\s+.+\n?)+)")
        for i, match in enumerate(dod_pattern.finditer(content), 1):
            bullets = [l for l in match.group(1).strip().split("\n")
                       if l.strip().startswith(("-", "*"))]
            if len(bullets) < 2:
                # Find line number
                line_num = content[:match.start()].count("\n") + 1
                feedback.append(LineFeedback(
                    file="BUILD_TICKETS.md",
                    line=line_num,
                    severity=Severity.WARNING,
                    rule_id="build-dod-sparse",
                    message=f"DoD {i} has only {len(bullets)} bullet points (need 2+)",
                    fix_hint="Add specific, testable completion criteria",
                ))

        return RuleResult(max(0, points), 5, feedback)

    @staticmethod
    def check_locations(pack: PitchPack) -> RuleResult:
        """Check location count (5 points)."""
        feedback = []
        points = 5
        content = pack.get_file_content("ACT1_LEVEL_GRAPH.md")

        start_line, end_line, locations = find_section(content, "Locations (6-10)")

        if not locations:
            feedback.append(LineFeedback(
                file="ACT1_LEVEL_GRAPH.md",
                line=1,
                severity=Severity.ERROR,
                rule_id="build-missing-locations",
                message="Locations section is missing",
                fix_hint="Add '## Locations (6-10)' with 6-10 locations",
            ))
            return RuleResult(0, 5, feedback)

        loc_matches = re.findall(r"L\d{2}_", locations)
        loc_count = len(loc_matches)

        if loc_count < 6:
            feedback.append(LineFeedback(
                file="ACT1_LEVEL_GRAPH.md",
                line=start_line,
                severity=Severity.WARNING,
                rule_id="build-too-few-locations",
                message=f"Only {loc_count} locations (need 6-10)",
                fix_hint="Add more locations to reach minimum of 6",
            ))
            points -= 3
        elif loc_count > 10:
            feedback.append(LineFeedback(
                file="ACT1_LEVEL_GRAPH.md",
                line=start_line,
                severity=Severity.WARNING,
                rule_id="build-too-many-locations",
                message=f"{loc_count} locations exceeds max of 10",
                fix_hint="Reduce scope to 6-10 key locations",
            ))
            points -= 2

        return RuleResult(max(0, points), 5, feedback)

    @staticmethod
    def check_anchors(pack: PitchPack) -> RuleResult:
        """Check anchor registry (5 points)."""
        feedback = []
        points = 5
        content = pack.get_file_content("ACT1_LEVEL_GRAPH.md")

        start_line, end_line, anchors = find_section(content, "Anchor Registry (minimum)")

        if not anchors:
            feedback.append(LineFeedback(
                file="ACT1_LEVEL_GRAPH.md",
                line=1,
                severity=Severity.ERROR,
                rule_id="build-missing-anchors",
                message="Anchor Registry section is missing",
                fix_hint="Add '## Anchor Registry (minimum)' with spawn and end anchors",
            ))
            return RuleResult(0, 5, feedback)

        if "A_SPAWN_START" not in anchors:
            feedback.append(LineFeedback(
                file="ACT1_LEVEL_GRAPH.md",
                line=start_line,
                severity=Severity.ERROR,
                rule_id="build-missing-spawn",
                message="Missing A_SPAWN_START anchor",
                fix_hint="Add A_SPAWN_START to define player spawn point",
            ))
            points -= 2

        if "A_SLICE_END" not in anchors:
            feedback.append(LineFeedback(
                file="ACT1_LEVEL_GRAPH.md",
                line=start_line,
                severity=Severity.ERROR,
                rule_id="build-missing-end",
                message="Missing A_SLICE_END anchor",
                fix_hint="Add A_SLICE_END to define slice completion point",
            ))
            points -= 2

        return RuleResult(max(0, points), 5, feedback)


# =============================================================================
# Playtestability Rules
# =============================================================================

class PlaytestabilityRules:
    """Rules for evaluating playtestability (15 points)."""

    @staticmethod
    def check_setup(pack: PitchPack) -> RuleResult:
        """Check setup section (4 points)."""
        feedback = []
        points = 4
        content = pack.get_file_content("PLAYTEST_SCRIPT.md")

        start_line, end_line, setup = find_section(content, "Setup")

        if not setup:
            feedback.append(LineFeedback(
                file="PLAYTEST_SCRIPT.md",
                line=1,
                severity=Severity.ERROR,
                rule_id="playtest-missing-setup",
                message="Setup section is missing",
                fix_hint="Add '## Setup' describing initial state",
            ))
            return RuleResult(0, 4, feedback)

        todo_line = has_todo(setup)
        if todo_line:
            feedback.append(LineFeedback(
                file="PLAYTEST_SCRIPT.md",
                line=start_line + todo_line - 1,
                severity=Severity.WARNING,
                rule_id="playtest-setup-incomplete",
                message="Setup contains TODO",
            ))
            points -= 2

        return RuleResult(max(0, points), 4, feedback)

    @staticmethod
    def check_steps(pack: PitchPack) -> RuleResult:
        """Check step-by-step run (6 points)."""
        feedback = []
        points = 6
        content = pack.get_file_content("PLAYTEST_SCRIPT.md")

        start_line, end_line, steps = find_section(content, "Step-by-step Run")

        if not steps:
            feedback.append(LineFeedback(
                file="PLAYTEST_SCRIPT.md",
                line=1,
                severity=Severity.ERROR,
                rule_id="playtest-missing-steps",
                message="Step-by-step Run section is missing",
                fix_hint="Add '## Step-by-step Run' with numbered steps",
            ))
            return RuleResult(0, 6, feedback)

        todo_line = has_todo(steps)
        if todo_line:
            feedback.append(LineFeedback(
                file="PLAYTEST_SCRIPT.md",
                line=start_line + todo_line - 1,
                severity=Severity.ERROR,
                rule_id="playtest-steps-incomplete",
                message="Step-by-step Run contains TODO",
            ))
            points -= 3

        numbered_steps = re.findall(r"^\d+\.", steps, re.MULTILINE)
        if len(numbered_steps) < 5:
            feedback.append(LineFeedback(
                file="PLAYTEST_SCRIPT.md",
                line=start_line,
                severity=Severity.WARNING,
                rule_id="playtest-too-few-steps",
                message=f"Only {len(numbered_steps)} steps (need at least 5)",
                fix_hint="Add more detailed steps to guide the playtest",
            ))
            points -= 2

        return RuleResult(max(0, points), 6, feedback)

    @staticmethod
    def check_outcomes(pack: PitchPack) -> RuleResult:
        """Check expected outcomes (3 points)."""
        feedback = []
        points = 3
        content = pack.get_file_content("PLAYTEST_SCRIPT.md")

        start_line, end_line, outcomes = find_section(content, "Expected Outcomes")

        if not outcomes:
            feedback.append(LineFeedback(
                file="PLAYTEST_SCRIPT.md",
                line=1,
                severity=Severity.ERROR,
                rule_id="playtest-missing-outcomes",
                message="Expected Outcomes section is missing",
                fix_hint="Add '## Expected Outcomes' with success criteria",
            ))
            return RuleResult(0, 3, feedback)

        todo_line = has_todo(outcomes)
        if todo_line:
            feedback.append(LineFeedback(
                file="PLAYTEST_SCRIPT.md",
                line=start_line + todo_line - 1,
                severity=Severity.WARNING,
                rule_id="playtest-outcomes-incomplete",
                message="Expected Outcomes contains TODO",
            ))
            points -= 2

        return RuleResult(max(0, points), 3, feedback)

    @staticmethod
    def check_bug_buckets(pack: PitchPack) -> RuleResult:
        """Check bug buckets (2 points)."""
        feedback = []
        points = 2
        content = pack.get_file_content("PLAYTEST_SCRIPT.md")

        start_line, end_line, buckets = find_section(content, "Bug Buckets")

        if not buckets:
            feedback.append(LineFeedback(
                file="PLAYTEST_SCRIPT.md",
                line=1,
                severity=Severity.WARNING,
                rule_id="playtest-missing-buckets",
                message="Bug Buckets section is missing",
                fix_hint="Add '## Bug Buckets' with Blocker/Major/Minor categories",
            ))
            return RuleResult(0, 2, feedback)

        required = ["Blocker", "Major", "Minor"]
        for bucket in required:
            if bucket not in buckets:
                feedback.append(LineFeedback(
                    file="PLAYTEST_SCRIPT.md",
                    line=start_line,
                    severity=Severity.SUGGESTION,
                    rule_id="playtest-missing-bucket",
                    message=f"Missing '{bucket}' bug bucket",
                ))

        return RuleResult(max(0, points), 2, feedback)
