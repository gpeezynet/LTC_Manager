"""
SliceFoundry scoring module.

Provides granular scoring with line-level feedback for pitch packs.
"""

from .scorer import score_pack, Scorer
from .rules import (
    ScoringRule,
    ClarityRules,
    CompletenessRules,
    ConsistencyRules,
    BuildabilityRules,
    PlaytestabilityRules,
)

__all__ = [
    "score_pack",
    "Scorer",
    "ScoringRule",
    "ClarityRules",
    "CompletenessRules",
    "ConsistencyRules",
    "BuildabilityRules",
    "PlaytestabilityRules",
]
