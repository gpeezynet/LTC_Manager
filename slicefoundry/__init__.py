"""
SliceFoundry - A pitch-pack factory for game vertical slice prototypes.

SliceFoundry helps game developers create, validate, score, and export
comprehensive documentation for 10-15 minute vertical slice prototypes.

Features:
- Create pitch packs from templates
- Validate packs against a strict schema
- Score packs with granular line-level feedback
- Generate packs from ideas using LLM
- Export to HTML, PDF, PPTX pitch decks
- Track scoring history over time
- Watch mode for live validation

Quick Start:
    from slicefoundry import score_pack, PitchPack

    # Load and score a pack
    report = score_pack("./my-game-pack")
    print(f"Score: {report.total_score}/100")

    # View feedback
    for feedback in report.feedback:
        print(f"{feedback.file}:{feedback.line} - {feedback.message}")
"""

__version__ = "2.0.0"

# Core types
from .types import (
    PitchPack,
    ScoringReport,
    LineFeedback,
    Severity,
    ScoreCategory,
    REQUIRED_FILES,
    OPTIONAL_FILES,
    FORBIDDEN_KEYWORDS,
)

# Scoring
from .scoring import score_pack, Scorer

# Configuration
from .config import (
    load_config,
    save_config,
    ensure_data_dir,
    get_data_dir,
)

# History
from .history import (
    get_history,
    get_latest,
    record_score,
    HistoryDB,
)

__all__ = [
    # Version
    "__version__",
    # Types
    "PitchPack",
    "ScoringReport",
    "LineFeedback",
    "Severity",
    "ScoreCategory",
    "REQUIRED_FILES",
    "OPTIONAL_FILES",
    "FORBIDDEN_KEYWORDS",
    # Scoring
    "score_pack",
    "Scorer",
    # Config
    "load_config",
    "save_config",
    "ensure_data_dir",
    "get_data_dir",
    # History
    "get_history",
    "get_latest",
    "record_score",
    "HistoryDB",
]
