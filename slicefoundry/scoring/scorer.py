"""
Main scoring engine for SliceFoundry pitch packs.

Orchestrates all scoring rules and produces comprehensive reports.
"""

from datetime import datetime
from pathlib import Path
from typing import Optional

from ..config import get_git_commit, load_config
from ..history import record_score as save_to_history
from ..types import (
    CategoryScore,
    LineFeedback,
    PitchPack,
    ScoreCategory,
    ScoringReport,
    ScoringWeights,
)
from .rules import (
    ClarityRules,
    CompletenessRules,
    ConsistencyRules,
    BuildabilityRules,
    PlaytestabilityRules,
    RuleResult,
)


class Scorer:
    """
    Main scoring engine for pitch packs.

    Evaluates packs across 5 categories with configurable weights:
    - Clarity (default 25%)
    - Completeness (default 20%)
    - Consistency (default 20%)
    - Buildability (default 20%)
    - Playtestability (default 15%)
    """

    def __init__(
        self,
        weights: Optional[ScoringWeights] = None,
        threshold: int = 70,
        record_history: bool = True,
    ):
        """
        Initialize the scorer.

        Args:
            weights: Custom scoring weights (defaults to config or standard weights)
            threshold: Passing threshold (default 70)
            record_history: Whether to record scores to history database
        """
        config = load_config()
        self.weights = weights or config.scoring
        self.threshold = threshold
        self.record_history = record_history

        # Validate weights sum to 100
        if not self.weights.validate_total():
            raise ValueError("Scoring weights must sum to 100")

    def score(self, pack_path: Path) -> ScoringReport:
        """
        Score a pitch pack.

        Args:
            pack_path: Path to the pack directory

        Returns:
            Complete scoring report with feedback
        """
        pack_path = Path(pack_path).resolve()
        pack = PitchPack.load(pack_path)

        # Evaluate each category
        breakdown = {}
        all_feedback = []

        # Clarity (25 points by default)
        clarity_result = self._score_clarity(pack)
        clarity_score = self._normalize_score(
            clarity_result, self.weights.clarity
        )
        breakdown[ScoreCategory.CLARITY] = clarity_score
        all_feedback.extend(clarity_score.feedback)

        # Completeness (20 points by default)
        completeness_result = self._score_completeness(pack)
        completeness_score = self._normalize_score(
            completeness_result, self.weights.completeness
        )
        breakdown[ScoreCategory.COMPLETENESS] = completeness_score
        all_feedback.extend(completeness_score.feedback)

        # Consistency (20 points by default)
        consistency_result = self._score_consistency(pack)
        consistency_score = self._normalize_score(
            consistency_result, self.weights.consistency
        )
        breakdown[ScoreCategory.CONSISTENCY] = consistency_score
        all_feedback.extend(consistency_score.feedback)

        # Buildability (20 points by default)
        buildability_result = self._score_buildability(pack)
        buildability_score = self._normalize_score(
            buildability_result, self.weights.buildability
        )
        breakdown[ScoreCategory.BUILDABILITY] = buildability_score
        all_feedback.extend(buildability_score.feedback)

        # Playtestability (15 points by default)
        playtestability_result = self._score_playtestability(pack)
        playtestability_score = self._normalize_score(
            playtestability_result, self.weights.playtestability
        )
        breakdown[ScoreCategory.PLAYTESTABILITY] = playtestability_score
        all_feedback.extend(playtestability_score.feedback)

        # Calculate total
        total_score = sum(cat.score for cat in breakdown.values())

        # Get git commit if available
        git_commit = get_git_commit(pack_path)

        # Build report
        report = ScoringReport(
            pack_path=str(pack_path),
            pack_name=pack.name,
            timestamp=datetime.now(),
            total_score=total_score,
            max_score=100,
            threshold=self.threshold,
            passed=total_score >= self.threshold,
            breakdown=breakdown,
            feedback=all_feedback,
            git_commit=git_commit,
        )

        # Record to history if enabled
        if self.record_history:
            try:
                save_to_history(report)
            except Exception:
                # Don't fail scoring if history save fails
                pass

        return report

    def _score_clarity(self, pack: PitchPack) -> RuleResult:
        """Evaluate clarity rules."""
        results = [
            ClarityRules.check_hook(pack),
            ClarityRules.check_slice_goal(pack),
            ClarityRules.check_start_end(pack),
            ClarityRules.check_objectives(pack),
            ClarityRules.check_core_loop_clarity(pack),
        ]
        return self._combine_results(results)

    def _score_completeness(self, pack: PitchPack) -> RuleResult:
        """Evaluate completeness rules."""
        results = [
            CompletenessRules.check_required_files(pack),
            CompletenessRules.check_pressure_system(pack),
            CompletenessRules.check_progress_metric(pack),
            CompletenessRules.check_fail_states(pack),
        ]
        return self._combine_results(results)

    def _score_consistency(self, pack: PitchPack) -> RuleResult:
        """Evaluate consistency rules."""
        results = [
            ConsistencyRules.check_forbidden_mechanics(pack),
            ConsistencyRules.check_scope_guardrails(pack),
            ConsistencyRules.check_in_out_scope(pack),
        ]
        return self._combine_results(results)

    def _score_buildability(self, pack: PitchPack) -> RuleResult:
        """Evaluate buildability rules."""
        results = [
            BuildabilityRules.check_tickets(pack),
            BuildabilityRules.check_dod_blocks(pack),
            BuildabilityRules.check_locations(pack),
            BuildabilityRules.check_anchors(pack),
        ]
        return self._combine_results(results)

    def _score_playtestability(self, pack: PitchPack) -> RuleResult:
        """Evaluate playtestability rules."""
        results = [
            PlaytestabilityRules.check_setup(pack),
            PlaytestabilityRules.check_steps(pack),
            PlaytestabilityRules.check_outcomes(pack),
            PlaytestabilityRules.check_bug_buckets(pack),
        ]
        return self._combine_results(results)

    def _combine_results(self, results: list[RuleResult]) -> RuleResult:
        """Combine multiple rule results into one."""
        total_points = sum(r.points_earned for r in results)
        max_points = sum(r.max_points for r in results)
        all_feedback = []
        for r in results:
            all_feedback.extend(r.feedback)
        return RuleResult(total_points, max_points, all_feedback)

    def _normalize_score(
        self, result: RuleResult, target_max: int
    ) -> CategoryScore:
        """
        Normalize a rule result to a target max score.

        For example, if rules earned 18/25 and target is 20,
        the normalized score would be 14/20.
        """
        if result.max_points == 0:
            normalized_score = 0
        else:
            ratio = result.points_earned / result.max_points
            normalized_score = round(ratio * target_max)

        return CategoryScore(
            category=ScoreCategory.CLARITY,  # Will be overwritten
            score=normalized_score,
            max_score=target_max,
            weight=target_max / 100,
            feedback=result.feedback,
        )


def score_pack(
    pack_path: Path,
    threshold: int = 70,
    weights: Optional[ScoringWeights] = None,
    record_history: bool = True,
) -> ScoringReport:
    """
    Score a pitch pack.

    Convenience function that creates a Scorer and runs it.

    Args:
        pack_path: Path to the pack directory
        threshold: Passing threshold (default 70)
        weights: Custom scoring weights
        record_history: Whether to record to history database

    Returns:
        Complete scoring report
    """
    scorer = Scorer(
        weights=weights,
        threshold=threshold,
        record_history=record_history,
    )
    return scorer.score(pack_path)
