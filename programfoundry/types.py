"""
Core types for ProgramFoundry specifications.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Optional


# =============================================================================
# Required Files
# =============================================================================

REQUIRED_FILES = [
    "CONCEPT.md",
    "ARCHITECTURE.md",
    "API_SPEC.md",
    "BUILD_TICKETS.md",
    "TEST_PLAN.md",
    "TECH_STACK.md",
]


# =============================================================================
# Severity & Categories
# =============================================================================

class Severity(Enum):
    """Severity levels for validation feedback."""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class ScoreCategory(Enum):
    """Scoring dimensions for program specifications."""
    CLARITY = "clarity"           # Is the problem well-defined?
    COMPLETENESS = "completeness" # Are all sections filled?
    CONSISTENCY = "consistency"   # Do components reference each other?
    BUILDABILITY = "buildability" # Are tickets actionable?
    TESTABILITY = "testability"   # Are criteria verifiable?


# =============================================================================
# Feedback & Scoring
# =============================================================================

@dataclass
class Feedback:
    """A single piece of feedback from validation or scoring."""
    file: str
    line: Optional[int]
    severity: Severity
    rule_id: str
    message: str
    fix_hint: Optional[str] = None


@dataclass
class CategoryScore:
    """Score for a single category."""
    category: ScoreCategory
    score: int
    max_score: int
    feedback: list[Feedback] = field(default_factory=list)


@dataclass
class ScoringReport:
    """Complete scoring report for a spec."""
    spec_path: str
    spec_name: str
    timestamp: datetime
    total_score: int
    threshold: int
    passed: bool
    breakdown: dict[ScoreCategory, CategoryScore]
    feedback: list[Feedback]
    git_commit: Optional[str] = None


# =============================================================================
# History
# =============================================================================

@dataclass
class HistoryEntry:
    """A historical scoring entry."""
    id: Optional[int]
    spec_path: str
    spec_name: str
    timestamp: datetime
    score: int
    breakdown: dict[str, int]
    git_commit: Optional[str]
    passed: bool


# =============================================================================
# Spec Pack
# =============================================================================

@dataclass
class SpecFile:
    """A single file in a spec pack."""
    name: str
    path: Path
    content: str


@dataclass
class ProgramSpec:
    """A complete program specification pack."""
    name: str
    path: Path
    files: dict[str, SpecFile] = field(default_factory=dict)

    @classmethod
    def load(cls, spec_path: Path) -> "ProgramSpec":
        """Load a spec from a directory."""
        spec = cls(name=spec_path.name, path=spec_path)

        for filename in REQUIRED_FILES:
            file_path = spec_path / filename
            if file_path.exists():
                content = file_path.read_text(encoding="utf-8")
                spec.files[filename] = SpecFile(
                    name=filename,
                    path=file_path,
                    content=content,
                )

        return spec

    def get_file(self, name: str) -> Optional[SpecFile]:
        """Get a file by name."""
        return self.files.get(name)

    @property
    def concept(self) -> Optional[str]:
        """Get CONCEPT.md content."""
        f = self.get_file("CONCEPT.md")
        return f.content if f else None

    @property
    def architecture(self) -> Optional[str]:
        """Get ARCHITECTURE.md content."""
        f = self.get_file("ARCHITECTURE.md")
        return f.content if f else None

    @property
    def api_spec(self) -> Optional[str]:
        """Get API_SPEC.md content."""
        f = self.get_file("API_SPEC.md")
        return f.content if f else None

    @property
    def build_tickets(self) -> Optional[str]:
        """Get BUILD_TICKETS.md content."""
        f = self.get_file("BUILD_TICKETS.md")
        return f.content if f else None

    @property
    def test_plan(self) -> Optional[str]:
        """Get TEST_PLAN.md content."""
        f = self.get_file("TEST_PLAN.md")
        return f.content if f else None

    @property
    def tech_stack(self) -> Optional[str]:
        """Get TECH_STACK.md content."""
        f = self.get_file("TECH_STACK.md")
        return f.content if f else None
