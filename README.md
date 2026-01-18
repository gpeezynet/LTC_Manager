# SliceFoundry

A pitch-pack factory for game vertical slice prototypes. Generate, validate, score, and export game pitch documentation with quality gates.

## Installation

```bash
# Install from source
pip install -e .

# Or install directly from GitHub
pip install git+https://github.com/gpeezynet/SliceFoundry_Studio.git
```

After installation, the `slicefoundry` command is available:

```bash
slicefoundry --help
```

## Quickstart

```bash
# 1. Create a new pitch pack from template
slicefoundry new my_game --title "My Game"

# 2. Fill in the generated files in docs/pitches/my_game/

# 3. Validate your pack
slicefoundry validate docs/pitches/my_game

# 4. Score your pack (fails below 70 by default)
slicefoundry score docs/pitches/my_game

# 5. Export for NotebookLM presentations
slicefoundry export docs/pitches/my_game

# 6. Start the web UI for visual management
slicefoundry serve
```

## What is a Pitch Pack?

A pitch pack is a complete set of documentation for a 10-15 minute vertical slice prototype. It includes:

| File | Purpose |
|------|---------|
| `PITCH_ONE_PAGER.md` | High-level concept (hook, fantasy, core loop) |
| `SLICE_SPEC.md` | Vertical slice contract (goals, systems, scope) |
| `ACT1_LEVEL_GRAPH.md` | Level design with locations and topology |
| `BUILD_TICKETS.md` | 5-phase implementation plan with DoD |
| `PLAYTEST_SCRIPT.md` | Step-by-step 10-15 min playtest procedure |
| `PRESENTATION_BRIEF.md` | Talk tracks for stakeholder presentations |

Optional files for asset generation:
- `ASSET_MANIFEST.yml` - Visual asset specifications
- `DIALOGUE.yml` - Character voice and dialogue specs

## Schema

See [docs/SCHEMA.md](docs/SCHEMA.md) for the complete schema definition including:
- Required sections for each file
- Field constraints and validation rules
- Scoring rubric (0-100 across 5 dimensions)
- Forbidden mechanics list

### Forbidden Mechanics

These are **strictly forbidden** in any pitch pack:
- Open world
- Economy / currency
- Crafting / crafting tree
- Skill tree / skill points
- Multiplayer / co-op

### Scoring Dimensions

Each pack is scored across 5 dimensions (0-20 points each):

1. **Slice Clarity** - Hook, goal, and boundary definition
2. **Core Loop Integrity** - Tight, repeatable, single pressure/progress
3. **Implementability** - Clear tickets, DoD, location count
4. **Scope Discipline** - No forbidden mechanics, explicit guardrails
5. **Playtestability** - Runnable script, specific steps, measurable outcomes

**Pass threshold:** 70/100 (configurable)

## CLI Commands

After installing with `pip install -e .`, use the `slicefoundry` command:

| Command | Description |
|---------|-------------|
| `slicefoundry serve` | Start the web UI at http://127.0.0.1:8000 |
| `slicefoundry validate <pack>` | Validate a pitch pack |
| `slicefoundry score <pack>` | Score a pack (0-100) |
| `slicefoundry render <pack>` | Render to HTML/PDF |
| `slicefoundry export <pack>` | Export for NotebookLM |
| `slicefoundry new <codename>` | Create a new pack from template |
| `slicefoundry prompt <idea>` | Generate prompts from an idea file |
| `slicefoundry test` | Run regression tests |

### Web UI

Start the SliceFoundry Studio web interface:

```bash
slicefoundry serve                    # Default: http://127.0.0.1:8000
slicefoundry serve --port 3000        # Custom port
slicefoundry serve --reload           # Auto-reload for development
```

## Tools (Direct Python)

### Generate Prompt Bundles

Generate LLM prompts from an idea file:

```bash
# From idea file
python tools/fill_prompt_bundle.py examples/ideas/lighthouse_keeper.txt

# With constraints
python tools/fill_prompt_bundle.py my_idea.txt \
  --platform "PC" \
  --camera "First-person" \
  --vibe "tense" \
  --session-length "10 minutes"

# From stdin
echo "A delivery driver racing a storm" | python tools/fill_prompt_bundle.py
```

Output: `bundles/prompts/<slug>/` containing prompts for each document.

### Validate Packs

```bash
python tools/validate_pitch_pack.py docs/pitches/my_game

# Checks:
# - All required files exist
# - No TODO markers in content
# - No forbidden keywords outside allowed contexts
# - Optional files validated if present
```

### Score Packs

```bash
# Basic scoring (fails below 70)
python tools/score_pitch_pack.py docs/pitches/my_game

# Custom threshold
python tools/score_pitch_pack.py docs/pitches/my_game --threshold 80

# JSON output
python tools/score_pitch_pack.py docs/pitches/my_game --json

# Quiet mode (just the score)
python tools/score_pitch_pack.py docs/pitches/my_game --quiet
```

### Render to HTML

```bash
python tools/render_pack.py docs/pitches/my_game

# Output: exports/my_game/PACK_RENDER.html
# If pandoc available: exports/my_game/PACK_RENDER.pdf
```

### Run Regression Tests

```bash
python tools/run_regression.py

# Tests:
# - Template validation
# - Example pack validation
# - Example pack scoring (threshold 70)
# - Render and export for each pack
```

## NotebookLM Presenter Mode

Export your pitch pack for use with Google NotebookLM to generate presentations, audio overviews, and more.

### Export Bundle

```bash
python tools/export_notebooklm_bundle.py docs/pitches/my_game

# Output: exports/my_game/notebooklm_bundle/
```

### Bundle Contents

| File | Purpose |
|------|---------|
| `PACK_RENDER.html` | Complete pack as single HTML |
| `PACK_RENDER.pdf` | PDF version (if pandoc available) |
| `PRESENTATION_BRIEF.md` | Talk tracks and presentation notes |
| `ASSET_MANIFEST.yml` | Visual asset specs (if included) |
| `DIALOGUE.yml` | Character/dialogue specs (if included) |
| `START_HERE_NOTEBOOKLM.md` | Usage instructions |
| `NOTEBOOKLM_STUDIO_PROMPTS.txt` | Ready-to-use prompts |

### Using with NotebookLM

1. Go to [NotebookLM](https://notebooklm.google.com/)
2. Create a new notebook
3. Upload `PACK_RENDER.html` and `PRESENTATION_BRIEF.md` as sources
4. Copy prompts from `NOTEBOOKLM_STUDIO_PROMPTS.txt`
5. Generate: slide decks, audio overviews, video scripts, mind maps

### Included Prompts

- **Slide Deck**: 10-12 slide presentation for stakeholders
- **Video Overview**: 2-4 minute script for team syncs
- **Audio Overview**: 6-12 minute deep-dive conversation
- **Mind Map**: Visual breakdown of pack structure
- **Executive Summary**: One-page summary for busy stakeholders

## Examples

### Idea Files

8 diverse game ideas in `examples/ideas/`:
- `lighthouse_keeper.txt` - Coastal storm survival
- `arctic_rescue.txt` - Frozen trek to beacon
- `subway_conductor.txt` - Night train horror
- `museum_heist.txt` - Stealth heist
- `volcano_researcher.txt` - Heat management survival
- `food_truck_dash.txt` - Urban delivery rush
- `night_librarian.txt` - Library void horror
- `coral_diver.txt` - Underwater photography

### Gold Packs

Complete example packs in `examples/packs/`:
- `lighthouse_keeper/` - Full pack scoring 90+
- `arctic_rescue/` - Full pack scoring 90+

## Pre-commit Checks

```bash
# Run all checks
python tools/pre_commit_check.py

# Quick mode (skip scoring)
python tools/pre_commit_check.py --quick

# Install as git hook
cp tools/pre_commit_check.py .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

## Directory Structure

```
SliceFoundry/
├── docs/
│   ├── SCHEMA.md                 # Schema definition and rubric
│   └── pitches/
│       ├── _TEMPLATE/            # Template files
│       ├── floodrun_01/          # Example pack
│       └── moonrun_01/           # WIP pack
├── examples/
│   ├── ideas/                    # 8 idea input files
│   └── packs/                    # 2 gold standard packs
├── bundles/
│   └── prompts/                  # Generated prompt bundles
├── exports/                      # Rendered packs and bundles
└── tools/
    ├── new_pitch_pack.ps1        # Create new pack from template
    ├── validate_pitch_pack.py    # Validate pack structure
    ├── score_pitch_pack.py       # Score pack 0-100
    ├── fill_prompt_bundle.py     # Generate LLM prompts
    ├── render_pack.py            # Render to HTML/PDF
    ├── export_notebooklm_bundle.py # Export for NotebookLM
    ├── run_regression.py         # Run test suite
    └── pre_commit_check.py       # Pre-commit validation
```

## Line Endings

This repository enforces LF line endings for all text files. The `.gitattributes` file handles this automatically.

If you see CRLF warnings after cloning on Windows, run:
```bash
git add --renormalize .
```

## Requirements

- Python 3.8+
- Optional: pandoc (for PDF export)

Install dependencies:

```bash
pip install -e .
```

This installs the `slicefoundry` command and all required packages (FastAPI, Uvicorn, Jinja2).

## License

MIT
