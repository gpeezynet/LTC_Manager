"""
Scoring system for program specifications.

Evaluates specs across five dimensions:
- Clarity: Is the problem well-defined?
- Completeness: Are all sections filled?
- Consistency: Do components reference each other?
- Buildability: Are tickets actionable?
- Testability: Are criteria verifiable?
"""

from .scorer import score_spec

__all__ = ["score_spec"]
