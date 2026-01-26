"""
Scoring rules for program specifications.

Each rule evaluates a specific aspect of spec quality and returns
points and feedback.
"""

import re
from typing import Optional

from ..types import Feedback, Severity, ProgramSpec


# =============================================================================
# Text Analysis Utilities
# =============================================================================

def has_todo(content: str) -> Optional[int]:
    """Check for TODO markers and return line number if found."""
    lines = content.split("\n")
    for i, line in enumerate(lines, 1):
        if "TODO" in line:
            return i
    return None


def count_sentences(text: str) -> int:
    """Count approximate number of sentences."""
    # Simple heuristic: count sentence-ending punctuation
    return len(re.findall(r'[.!?]+', text))


def extract_section(content: str, header: str) -> Optional[str]:
    """Extract content under a markdown header."""
    pattern = rf"^##\s+{re.escape(header)}\s*\n(.*?)(?=^##\s|\Z)"
    match = re.search(pattern, content, re.MULTILINE | re.DOTALL)
    if match:
        return match.group(1).strip()
    return None


def has_content(text: Optional[str]) -> bool:
    """Check if text has meaningful content (not just TODO or whitespace)."""
    if not text:
        return False
    cleaned = text.strip()
    if not cleaned:
        return False
    if cleaned == "TODO" or cleaned.startswith("TODO"):
        return False
    return True


# =============================================================================
# Clarity Rules (25 points)
# =============================================================================

def check_problem_statement(spec: ProgramSpec) -> tuple[int, list[Feedback]]:
    """
    Check that problem statement is concise and clear.
    Max: 5 points
    """
    feedback = []
    points = 0

    if not spec.concept:
        feedback.append(Feedback(
            file="CONCEPT.md",
            line=None,
            severity=Severity.ERROR,
            rule_id="clarity-missing-concept",
            message="Missing CONCEPT.md file",
            fix_hint="Create CONCEPT.md with problem statement",
        ))
        return 0, feedback

    problem = extract_section(spec.concept, "Problem Statement")
    if not has_content(problem):
        feedback.append(Feedback(
            file="CONCEPT.md",
            line=None,
            severity=Severity.ERROR,
            rule_id="clarity-no-problem",
            message="Problem Statement section is empty or TODO",
            fix_hint="Define the problem this software solves",
        ))
    else:
        points += 3
        sentences = count_sentences(problem)
        if sentences <= 3:
            points += 2  # Bonus for conciseness
        else:
            feedback.append(Feedback(
                file="CONCEPT.md",
                line=None,
                severity=Severity.WARNING,
                rule_id="clarity-verbose-problem",
                message=f"Problem statement is {sentences} sentences (aim for <=3)",
                fix_hint="Distill to the core problem",
            ))

    return points, feedback


def check_target_users(spec: ProgramSpec) -> tuple[int, list[Feedback]]:
    """
    Check that target users are defined.
    Max: 5 points
    """
    feedback = []
    points = 0

    if not spec.concept:
        return 0, feedback

    users = extract_section(spec.concept, "Target Users")
    if not has_content(users):
        feedback.append(Feedback(
            file="CONCEPT.md",
            line=None,
            severity=Severity.ERROR,
            rule_id="clarity-no-users",
            message="Target Users section is empty or TODO",
            fix_hint="Define who will use this software",
        ))
    else:
        points += 5

    return points, feedback


def check_success_criteria(spec: ProgramSpec) -> tuple[int, list[Feedback]]:
    """
    Check that success criteria are measurable.
    Max: 10 points
    """
    feedback = []
    points = 0

    if not spec.concept:
        return 0, feedback

    criteria = extract_section(spec.concept, "Success Criteria")
    if not has_content(criteria):
        feedback.append(Feedback(
            file="CONCEPT.md",
            line=None,
            severity=Severity.ERROR,
            rule_id="clarity-no-criteria",
            message="Success Criteria section is empty or TODO",
            fix_hint="Define measurable success criteria",
        ))
    else:
        points += 5
        # Check for measurable language
        measurable_words = ["measure", "metric", "%", "time", "count", "rate", "latency"]
        if any(word in criteria.lower() for word in measurable_words):
            points += 5
        else:
            feedback.append(Feedback(
                file="CONCEPT.md",
                line=None,
                severity=Severity.WARNING,
                rule_id="clarity-vague-criteria",
                message="Success criteria may not be measurable",
                fix_hint="Add specific metrics (e.g., 'response time < 200ms')",
            ))

    return points, feedback


def check_out_of_scope(spec: ProgramSpec) -> tuple[int, list[Feedback]]:
    """
    Check that out of scope is specific.
    Max: 5 points
    """
    feedback = []
    points = 0

    if not spec.concept:
        return 0, feedback

    out_of_scope = extract_section(spec.concept, "Out of Scope")
    if not has_content(out_of_scope):
        feedback.append(Feedback(
            file="CONCEPT.md",
            line=None,
            severity=Severity.WARNING,
            rule_id="clarity-no-scope-limits",
            message="Out of Scope section is empty",
            fix_hint="Define what you're NOT building to prevent scope creep",
        ))
    else:
        points += 5

    return points, feedback


# =============================================================================
# Completeness Rules (25 points)
# =============================================================================

def check_all_files_present(spec: ProgramSpec) -> tuple[int, list[Feedback]]:
    """
    Check that all required files exist.
    Max: 6 points (1 per file)
    """
    from ..types import REQUIRED_FILES

    feedback = []
    points = 0

    for filename in REQUIRED_FILES:
        if filename in spec.files:
            points += 1
        else:
            feedback.append(Feedback(
                file=filename,
                line=None,
                severity=Severity.ERROR,
                rule_id="completeness-missing-file",
                message=f"Missing required file: {filename}",
                fix_hint=f"Create {filename} from template",
            ))

    return points, feedback


def check_no_todos(spec: ProgramSpec) -> tuple[int, list[Feedback]]:
    """
    Check that no TODO markers remain.
    Max: 10 points
    """
    feedback = []
    points = 10  # Start with full points, deduct for TODOs

    for filename, spec_file in spec.files.items():
        line_num = has_todo(spec_file.content)
        if line_num:
            points -= 2
            feedback.append(Feedback(
                file=filename,
                line=line_num,
                severity=Severity.ERROR,
                rule_id="completeness-has-todo",
                message=f"TODO marker found on line {line_num}",
                fix_hint="Replace TODO with actual content",
            ))

    return max(0, points), feedback


# =============================================================================
# More rules to implement...
# =============================================================================

# TODO: Implement consistency rules
# TODO: Implement buildability rules
# TODO: Implement testability rules
