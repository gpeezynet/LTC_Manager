"""
Main scoring logic for program specifications.
"""

from datetime import datetime
from pathlib import Path
from typing import Optional

from ..types import (
    ProgramSpec,
    ScoringReport,
    CategoryScore,
    ScoreCategory,
    Feedback,
    Severity,
)


# =============================================================================
# Score Weights
# =============================================================================

MAX_SCORES = {
    ScoreCategory.CLARITY: 25,
    ScoreCategory.COMPLETENESS: 25,
    ScoreCategory.CONSISTENCY: 20,
    ScoreCategory.BUILDABILITY: 20,
    ScoreCategory.TESTABILITY: 10,
}


# =============================================================================
# Scoring Functions (TODO: Implement)
# =============================================================================

def score_clarity(spec: ProgramSpec) -> CategoryScore:
    """
    Score the clarity of the specification.

    Checks:
    - Problem statement is concise (<3 sentences)
    - Target users explicitly defined
    - Success criteria are measurable
    - Out of scope is specific
    """
    # TODO: Implement clarity scoring
    return CategoryScore(
        category=ScoreCategory.CLARITY,
        score=0,
        max_score=MAX_SCORES[ScoreCategory.CLARITY],
        feedback=[
            Feedback(
                file="CONCEPT.md",
                line=None,
                severity=Severity.INFO,
                rule_id="clarity-not-implemented",
                message="Clarity scoring not yet implemented",
                fix_hint=None,
            )
        ],
    )


def score_completeness(spec: ProgramSpec) -> CategoryScore:
    """
    Score the completeness of the specification.

    Checks:
    - All required files present
    - All template sections filled
    - No TODO markers
    - API endpoints have examples
    """
    # TODO: Implement completeness scoring
    return CategoryScore(
        category=ScoreCategory.COMPLETENESS,
        score=0,
        max_score=MAX_SCORES[ScoreCategory.COMPLETENESS],
        feedback=[
            Feedback(
                file="*",
                line=None,
                severity=Severity.INFO,
                rule_id="completeness-not-implemented",
                message="Completeness scoring not yet implemented",
                fix_hint=None,
            )
        ],
    )


def score_consistency(spec: ProgramSpec) -> CategoryScore:
    """
    Score the consistency of the specification.

    Checks:
    - Components in ARCHITECTURE appear in API_SPEC
    - Tech choices in TECH_STACK used in ARCHITECTURE
    - Test cases reference BUILD_TICKETS
    """
    # TODO: Implement consistency scoring
    return CategoryScore(
        category=ScoreCategory.CONSISTENCY,
        score=0,
        max_score=MAX_SCORES[ScoreCategory.CONSISTENCY],
        feedback=[
            Feedback(
                file="*",
                line=None,
                severity=Severity.INFO,
                rule_id="consistency-not-implemented",
                message="Consistency scoring not yet implemented",
                fix_hint=None,
            )
        ],
    )


def score_buildability(spec: ProgramSpec) -> CategoryScore:
    """
    Score the buildability of the specification.

    Checks:
    - Tickets have specific tasks
    - DoD is binary (yes/no answerable)
    - Phases have clear goals
    - Dependencies noted
    """
    # TODO: Implement buildability scoring
    return CategoryScore(
        category=ScoreCategory.BUILDABILITY,
        score=0,
        max_score=MAX_SCORES[ScoreCategory.BUILDABILITY],
        feedback=[
            Feedback(
                file="BUILD_TICKETS.md",
                line=None,
                severity=Severity.INFO,
                rule_id="buildability-not-implemented",
                message="Buildability scoring not yet implemented",
                fix_hint=None,
            )
        ],
    )


def score_testability(spec: ProgramSpec) -> CategoryScore:
    """
    Score the testability of the specification.

    Checks:
    - Test cases have preconditions
    - Expected results are specific
    - Coverage targets defined
    """
    # TODO: Implement testability scoring
    return CategoryScore(
        category=ScoreCategory.TESTABILITY,
        score=0,
        max_score=MAX_SCORES[ScoreCategory.TESTABILITY],
        feedback=[
            Feedback(
                file="TEST_PLAN.md",
                line=None,
                severity=Severity.INFO,
                rule_id="testability-not-implemented",
                message="Testability scoring not yet implemented",
                fix_hint=None,
            )
        ],
    )


# =============================================================================
# Main Scoring Function
# =============================================================================

def score_spec(
    spec_path: Path,
    threshold: int = 70,
    record_history: bool = True,
) -> ScoringReport:
    """
    Score a program specification.

    Args:
        spec_path: Path to the spec directory
        threshold: Minimum score to pass (default: 70)
        record_history: Whether to save to history (default: True)

    Returns:
        ScoringReport with scores and feedback
    """
    spec = ProgramSpec.load(spec_path)

    # Score each category
    breakdown = {
        ScoreCategory.CLARITY: score_clarity(spec),
        ScoreCategory.COMPLETENESS: score_completeness(spec),
        ScoreCategory.CONSISTENCY: score_consistency(spec),
        ScoreCategory.BUILDABILITY: score_buildability(spec),
        ScoreCategory.TESTABILITY: score_testability(spec),
    }

    # Calculate total
    total_score = sum(cat.score for cat in breakdown.values())

    # Collect all feedback
    all_feedback = []
    for cat_score in breakdown.values():
        all_feedback.extend(cat_score.feedback)

    # Get git commit if available
    git_commit = _get_git_commit(spec_path)

    report = ScoringReport(
        spec_path=str(spec_path),
        spec_name=spec.name,
        timestamp=datetime.now(),
        total_score=total_score,
        threshold=threshold,
        passed=total_score >= threshold,
        breakdown=breakdown,
        feedback=all_feedback,
        git_commit=git_commit,
    )

    # TODO: Record to history if enabled

    return report


def _get_git_commit(path: Path) -> Optional[str]:
    """Get the current git commit hash."""
    import subprocess

    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=path,
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass

    return None
