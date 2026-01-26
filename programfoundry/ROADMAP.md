# ProgramFoundry - Implementation Roadmap

> A specification factory that transforms program ideas into structured,
> actionable build plans ready for implementation.

## Vision

Take any software idea - from a simple CLI tool to a complex distributed system -
and produce a complete specification pack that an AI or developer can follow
to build it. Like SliceFoundry does for game pitches, ProgramFoundry does for
software projects.

## Core Workflow

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Idea.md    │────▶│  LLM Draft  │────▶│  Spec Pack  │────▶│   Realize   │
│ (freeform)  │     │  (prompts)  │     │ (validated) │     │   (build)   │
└─────────────┘     └─────────────┘     └─────────────┘     └─────────────┘
```

## Spec Pack Contents

| File | Purpose | SliceFoundry Equivalent |
|------|---------|-------------------------|
| `CONCEPT.md` | Problem, users, value prop | `PITCH_ONE_PAGER.md` |
| `ARCHITECTURE.md` | System design, components | `SLICE_SPEC.md` |
| `API_SPEC.md` | Interfaces, data models | `ACT1_LEVEL_GRAPH.md` |
| `BUILD_TICKETS.md` | Phased implementation plan | `BUILD_TICKETS.md` |
| `TEST_PLAN.md` | Testing strategy, cases | `PLAYTEST_SCRIPT.md` |
| `TECH_STACK.md` | Technology choices | (new) |

---

## Phase 0: Foundation (Reuse from SliceFoundry)

### T0.1: Shared Infrastructure
These components can be directly reused or minimally adapted:
- [x] `config.py` - Configuration management
- [x] `console.py` - Rich terminal output
- [x] `history.py` - SQLite history tracking
- [x] `llm/client.py` - LLM client abstraction
- [ ] Copy and adapt for `programfoundry/`

### T0.2: Template Structure
- [x] Create `docs/programs/_TEMPLATE/`
- [x] `CONCEPT.md` template
- [x] `ARCHITECTURE.md` template
- [x] `API_SPEC.md` template
- [x] `BUILD_TICKETS.md` template
- [x] `TEST_PLAN.md` template
- [x] `TECH_STACK.md` template

---

## Phase 1: Core Types & Validation

### T1.1: Define Types (`programfoundry/types.py`)
```python
# Key types to define:
- ProgramSpec      # Container for all spec files
- SpecFile         # Individual file with content
- ValidationResult # Errors/warnings from validation
- ScoringReport    # Quality score breakdown
- HistoryEntry     # For tracking spec evolution
```
**DoD**: Types defined with Pydantic models, tests pass

### T1.2: Validation Rules (`programfoundry/validation/`)
Checks to implement:
- [ ] All required files present
- [ ] No TODO markers in final specs
- [ ] ARCHITECTURE references match API_SPEC
- [ ] BUILD_TICKETS phases are sequential
- [ ] TEST_PLAN covers BUILD_TICKETS acceptance criteria
- [ ] TECH_STACK choices mentioned in ARCHITECTURE

**DoD**: `programfoundry validate <spec>` works

### T1.3: Basic CLI (`programfoundry/cli.py`)
Commands to implement:
```bash
programfoundry new <name>        # Create from template
programfoundry validate <spec>   # Check for issues
programfoundry list              # Show all specs
```
**DoD**: Can create and validate a spec manually

---

## Phase 2: Scoring System

### T2.1: Scoring Dimensions (`programfoundry/scoring/rules.py`)

| Dimension | Max Points | What It Measures |
|-----------|------------|------------------|
| Clarity | 25 | Is the problem well-defined? |
| Completeness | 25 | Are all sections filled? |
| Consistency | 20 | Do components reference each other correctly? |
| Buildability | 20 | Are tickets actionable with clear DoD? |
| Testability | 10 | Are acceptance criteria verifiable? |

### T2.2: Rule Implementation
Each dimension needs rules like:

**Clarity Rules**:
- Problem statement < 3 sentences
- Target user explicitly defined
- Success criteria are measurable
- Out of scope is specific, not vague

**Completeness Rules**:
- All template sections filled
- No TODO markers
- API endpoints have request/response examples
- Build tickets have DoD

**Consistency Rules**:
- Components in ARCHITECTURE appear in API_SPEC
- Tech choices in TECH_STACK used in ARCHITECTURE
- Test cases cover BUILD_TICKETS acceptance criteria

**Buildability Rules**:
- Tickets have specific tasks, not vague descriptions
- DoD is binary (can answer yes/no)
- Phases have clear goals
- Dependencies between tickets noted

**Testability Rules**:
- Test cases have preconditions
- Expected results are specific
- Coverage targets defined

**DoD**: `programfoundry score <spec>` returns 0-100

---

## Phase 3: LLM Integration

### T3.1: Prompt Engineering (`programfoundry/prompts/`)

System prompt structure:
```
You are a senior software architect creating specifications.

QUALITY RULES:
- Be specific, not generic
- No TODO markers in output
- Every component must connect to others
- Build tickets must be actionable

OUTPUT FORMAT:
[Specific format for each file type]
```

### T3.2: Drafter (`programfoundry/llm/drafter.py`)
```python
class Drafter:
    def draft(self, idea: str, output_dir: Path) -> DraftResult:
        """Generate complete spec pack from idea."""
        # 1. Parse idea for key info
        # 2. Generate each file with appropriate prompt
        # 3. Cross-reference for consistency
        # 4. Return result with token usage
```

### T3.3: Reviewer (`programfoundry/llm/reviewer.py`)
```python
class Reviewer:
    def review(self, spec_path: Path) -> str:
        """Get LLM feedback on spec quality."""
        # 1. Load all spec files
        # 2. Analyze for issues
        # 3. Suggest improvements
```

**DoD**: `programfoundry draft idea.md -o ./my-spec/` generates valid spec

---

## Phase 4: Advanced Features

### T4.1: Spec Diff & Evolution
- Compare two versions of a spec
- Track what changed between scores
- Suggest what to improve next

### T4.2: Export Formats
- Export to GitHub Issues
- Export to Linear/Jira
- Export to Markdown bundle for AI consumption

### T4.3: Realize Integration (Future)
- Feed spec to coding AI
- Track implementation progress against spec
- Update spec based on implementation learnings

---

## File Structure (Target)

```
programfoundry/
├── __init__.py
├── cli.py                    # Main CLI entry point
├── config.py                 # Configuration (adapt from slicefoundry)
├── console.py                # Rich output (adapt from slicefoundry)
├── types.py                  # ProgramSpec, SpecFile, etc.
├── history.py                # Track spec history
├── validation/
│   ├── __init__.py
│   └── rules.py              # Validation rules
├── scoring/
│   ├── __init__.py
│   ├── rules.py              # Scoring rules by dimension
│   └── scorer.py             # Main scoring logic
├── llm/
│   ├── __init__.py
│   ├── client.py             # LLM abstraction (share with slicefoundry)
│   ├── drafter.py            # Generate specs from ideas
│   └── reviewer.py           # Review existing specs
└── prompts/
    ├── system.j2             # Base system prompt
    ├── concept.j2            # CONCEPT.md generation
    ├── architecture.j2       # ARCHITECTURE.md generation
    ├── api_spec.j2           # API_SPEC.md generation
    ├── build_tickets.j2      # BUILD_TICKETS.md generation
    ├── test_plan.j2          # TEST_PLAN.md generation
    └── tech_stack.j2         # TECH_STACK.md generation

docs/programs/
├── _TEMPLATE/                # Template for new specs
│   ├── CONCEPT.md
│   ├── ARCHITECTURE.md
│   ├── API_SPEC.md
│   ├── BUILD_TICKETS.md
│   ├── TEST_PLAN.md
│   └── TECH_STACK.md
└── [project_name]/           # Generated specs go here
```

---

## CLI Commands (Target)

```bash
# Core commands
programfoundry new <name>              # Create spec from template
programfoundry validate <spec>         # Check for issues
programfoundry score <spec>            # Score quality (0-100)
programfoundry list                    # List all specs

# LLM commands
programfoundry draft <idea> -o <dir>   # Generate spec from idea
programfoundry review <spec>           # Get AI feedback
programfoundry improve <spec>          # AI suggests improvements

# History & tracking
programfoundry history [spec]          # View score history
programfoundry diff <v1> <v2>          # Compare spec versions

# Export
programfoundry export github <spec>    # Export as GitHub issues
programfoundry export bundle <spec>    # Export as AI-ready bundle
```

---

## Success Criteria

1. **Dogfooding**: ProgramFoundry can spec itself (this document is proof of concept)
2. **Quality**: Generated specs score 70+ without manual editing
3. **Actionable**: A developer can start building from the spec immediately
4. **Traceable**: Can track spec evolution and improvement over time

---

## Next Steps (Immediate)

1. [ ] Copy shared infrastructure from `slicefoundry/`
2. [ ] Implement `types.py` with core data models
3. [ ] Implement basic `validate` command
4. [ ] Implement scoring rules
5. [ ] Test with manual spec creation
6. [ ] Add LLM drafting
