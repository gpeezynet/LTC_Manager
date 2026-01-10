#!/usr/bin/env python3
"""
Generate a prompt bundle for filling a pitch pack.

Input: idea.txt file OR stdin + optional constraints.
Output: bundles/prompts/<slug>/ containing prompt files for each document.

No API keys required - generates prompts for use with any LLM.
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

FORBIDDEN_MECHANICS = [
    "open world",
    "economy / currency",
    "crafting / crafting tree",
    "skill tree / skill points",
    "multiplayer / co-op",
]

SCHEMA_CONSTRAINTS = """
## Schema Constraints (MUST FOLLOW)

### Forbidden Mechanics
You MUST NOT include any of these mechanics in the design:
- Open world
- Economy / currency systems
- Crafting / crafting tree
- Skill tree / skill points
- Multiplayer / co-op

### Scope Limits
- Maximum 3-5 player interactions
- Exactly 1 pressure system (timer, meter, threat, etc.)
- Exactly 1 progress metric (countable indicator)
- 6-10 locations maximum
- Slice must be completable in 10-15 minutes
"""


def slugify(text: str) -> str:
    """Convert text to a valid directory slug."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "_", text)
    return text[:40]


def generate_master_prompt(idea: str, constraints: dict) -> str:
    """Generate the master context prompt."""
    return f"""# SliceFoundry Pitch Pack Generation

## Your Task
You are generating a complete pitch pack for a vertical slice game prototype.
A vertical slice is a 10-15 minute playable segment that proves the core gameplay loop.

## The Idea
{idea}

## Constraints
- Platform: {constraints.get('platform', 'PC')}
- Camera: {constraints.get('camera', 'Third-person')}
- Vibe: {constraints.get('vibe', 'Not specified')}
- Target Session Length: {constraints.get('session_length', '10-15 minutes')}

{SCHEMA_CONSTRAINTS}

## Output Format
You will generate 5 markdown documents that form a complete pitch pack:
1. PITCH_ONE_PAGER.md - High-level concept
2. SLICE_SPEC.md - Vertical slice contract
3. ACT1_LEVEL_GRAPH.md - Level design blueprint
4. BUILD_TICKETS.md - Implementation phases
5. PLAYTEST_SCRIPT.md - Playtest procedure

Each document has specific required sections. Follow the prompts for each document carefully.

## Quality Bar
- No TODO markers in final output
- All sections must be filled with specific, actionable content
- Hook must be a single punchy sentence under 30 words
- Core loop must use action verbs and be completable in 10-15 min
- Each build ticket must have 2+ Definition of Done bullet points
- Playtest script must have 5+ numbered steps
"""


def generate_pitch_one_pager_prompt(idea: str, constraints: dict) -> str:
    """Generate prompt for PITCH_ONE_PAGER.md."""
    return f"""# Generate: PITCH_ONE_PAGER.md

## Context
You are creating the one-pager for a vertical slice pitch pack.

## The Idea
{idea}

## Constraints
- Platform: {constraints.get('platform', 'PC')}
- Camera: {constraints.get('camera', 'Third-person')}
- Vibe: {constraints.get('vibe', 'Not specified')}

{SCHEMA_CONSTRAINTS}

## Required Sections (copy this structure exactly)

```markdown
# [GAME_TITLE] - Pitch One Pager

## Hook (1 sentence)
[Single sentence, max 30 words. Must convey core tension/action. Make it punchy.]

## Player Fantasy
[1-2 sentences describing what the player FEELS like while playing.]

## Core Loop (10-15 min slice)
[Describe the repeatable action cycle. Use action verbs: run, jump, collect, deliver, etc.]

## Differentiators
[1-3 bullet points explaining what makes this unique.]

## Target Platform
[Specify: PC, console, mobile, etc.]

## Comparables + Why We Win
[Reference 1-3 existing games and explain how this is different/better.]

## Scope Guardrails
- No open world
- No economy/currency
- No crafting tree
- 3-5 interactions max
- 1 pressure system, 1 progress metric
```

## Rules
- Hook MUST be under 30 words
- Core loop MUST be completable in 10-15 minutes
- DO NOT use any forbidden mechanics
- Be specific, not generic
- No TODO markers
"""


def generate_slice_spec_prompt(idea: str, constraints: dict) -> str:
    """Generate prompt for SLICE_SPEC.md."""
    return f"""# Generate: SLICE_SPEC.md

## Context
You are creating the vertical slice specification - the contract for what the prototype must deliver.

## The Idea
{idea}

## Constraints
- Platform: {constraints.get('platform', 'PC')}
- Session Length: {constraints.get('session_length', '10-15 minutes')}

{SCHEMA_CONSTRAINTS}

## Required Sections (copy this structure exactly)

```markdown
# [GAME_TITLE] - Slice Spec (Vertical Slice Contract)

## Slice Goal
[1-2 sentences stating what the slice proves about the game.]

## Start / End
- Start: [Specific location and initial state]
- End: [Specific end condition and location]

## Objectives (Player-facing)
[Clear goal statement the player understands - what are they trying to do?]

## Pressure System (one)
[Exactly ONE pressure mechanic: timer, rising meter, approaching threat, etc.]

## Progress Metric (one)
[Exactly ONE countable progress indicator: deliveries 0/3, distance %, etc.]

## Fail States
[At least one explicit failure condition - what causes game over?]

## In / Out of Scope
### In
- [List what IS included in this slice]
- [Be specific: number of locations, interactions, mechanics]
### Out
- Economy, vendors, skill trees, crafting systems
- Open world streaming
- Multiplayer
```

## Rules
- Only ONE pressure system allowed
- Only ONE progress metric allowed
- Must define at least one fail state
- Out of Scope MUST list forbidden mechanics
- Be specific about what's in scope
- No TODO markers
"""


def generate_level_graph_prompt(idea: str, constraints: dict) -> str:
    """Generate prompt for ACT1_LEVEL_GRAPH.md."""
    return f"""# Generate: ACT1_LEVEL_GRAPH.md

## Context
You are creating the level design blueprint with locations, anchors, and topology.

## The Idea
{idea}

## Constraints
- Camera: {constraints.get('camera', 'Third-person')}
- Vibe: {constraints.get('vibe', 'Not specified')}

{SCHEMA_CONSTRAINTS}

## Required Sections (copy this structure exactly)

```markdown
# [GAME_TITLE] - Act 1 Level Graph

## Locations (6-10)
- L01_ [LocationName] - [Brief description]
- L02_ [LocationName] - [Brief description]
- L03_ [LocationName] - [Brief description]
- L04_ [LocationName] - [Brief description]
- L05_ [LocationName] - [Brief description]
- L06_ [LocationName] - [Brief description]
[Add up to L10 if needed, but minimum 6]

## Anchor Registry (minimum)
- A_SPAWN_START - [Where player spawns]
- A_EXIT_L01_TO_L02 - [Transition point]
- A_EXIT_L02_TO_L03 - [Transition point]
- A_EXIT_L03_TO_L04 - [Transition point]
- A_EXIT_L04_TO_L05 - [Transition point]
- A_EXIT_L05_TO_L06 - [Transition point]
- A_SLICE_END - [Where slice concludes]

## Topology (Mermaid)
```mermaid
graph TD
  L01-->L02
  L02-->L03
  L03-->L04
  L04-->L05
  L05-->L06
```
[Modify graph to show actual connections, can include branches]
```

## Rules
- Minimum 6 locations, maximum 10
- Location IDs MUST follow L##_ pattern (e.g., L01_Trailhead)
- MUST include A_SPAWN_START and A_SLICE_END anchors
- Mermaid graph must reference all defined locations
- Locations should match the game's vibe and setting
- No TODO markers
"""


def generate_build_tickets_prompt(idea: str, constraints: dict) -> str:
    """Generate prompt for BUILD_TICKETS.md."""
    return f"""# Generate: BUILD_TICKETS.md

## Context
You are creating ordered implementation phases with clear Definition of Done criteria.

## The Idea
{idea}

{SCHEMA_CONSTRAINTS}

## Required Sections (copy this structure exactly)

```markdown
# [GAME_TITLE] - Build Tickets (Ordered)

## T01 - Slice Skeleton
**DoD**
- Locations exist (graybox ok)
- Traversal start->end works
- [Add 1-2 more specific to this game]

## T02 - Interactions (3-5 max)
**DoD**
- Interact prompts work
- State updates correctly
- [List the specific 3-5 interactions for this game]

## T03 - Pressure System (one meter)
**DoD**
- [Name the specific pressure system]
- Meter changes from triggers
- Clear fail/response behavior
- [Add specific trigger conditions]

## T04 - Progress Metric (one meter)
**DoD**
- [Name the specific progress metric]
- Progress updates on completion
- End condition triggers correctly
- [Add specific win conditions]

## T05 - Playtest Support
**DoD**
- Debug reset / quick run available
- Minimal HUD readout for pressure + progress
- [Add specific debug features needed]
```

## Rules
- All 5 ticket phases required (T01-T05)
- Each ticket MUST have **DoD** block
- DoD must contain at least 2 bullet points
- T02 must not exceed 5 interactions
- Be specific to this game, not generic
- No TODO markers
"""


def generate_playtest_script_prompt(idea: str, constraints: dict) -> str:
    """Generate prompt for PLAYTEST_SCRIPT.md."""
    return f"""# Generate: PLAYTEST_SCRIPT.md

## Context
You are creating a step-by-step 10-15 minute playtest procedure.

## The Idea
{idea}

## Constraints
- Session Length: {constraints.get('session_length', '10-15 minutes')}

{SCHEMA_CONSTRAINTS}

## Required Sections (copy this structure exactly)

```markdown
# [GAME_TITLE] - Playtest Script (10-15 min)

## Setup
[Describe initial state: starting location, meter values, any initial inventory/state]

## Step-by-step Run
1. [First action the player takes]
2. [Second action]
3. [Third action]
4. [Fourth action]
5. [Fifth action]
[Add more steps as needed to cover the full 10-15 min flow]

## Expected Outcomes
- [What should happen if everything works correctly]
- [How long should it take]
- [What meters/states should change]

## Bug Buckets
- Blocker (can't finish slice)
- Major (loop breaks / meter incorrect)
- Minor (UI/text issues)
```

## Rules
- Setup MUST specify starting location and meter states
- Step-by-step MUST have at least 5 numbered steps
- Bug buckets MUST include all three severity levels
- Steps should be specific and testable
- Expected outcomes should be measurable
- No TODO markers
"""


def main():
    parser = argparse.ArgumentParser(
        description="Generate a prompt bundle for filling a pitch pack."
    )
    parser.add_argument(
        "idea_file",
        nargs="?",
        help="Path to idea.txt file (or use stdin if not provided)"
    )
    parser.add_argument(
        "--platform", "-p",
        default="PC",
        help="Target platform (default: PC)"
    )
    parser.add_argument(
        "--camera", "-c",
        default="Third-person",
        help="Camera style (default: Third-person)"
    )
    parser.add_argument(
        "--vibe", "-v",
        default="Not specified",
        help="Game vibe/mood (e.g., 'tense', 'cozy', 'mysterious')"
    )
    parser.add_argument(
        "--session-length", "-s",
        default="10-15 minutes",
        help="Target session length (default: 10-15 minutes)"
    )
    parser.add_argument(
        "--slug",
        help="Output directory slug (auto-generated from idea if not provided)"
    )
    parser.add_argument(
        "--output-dir", "-o",
        default="bundles/prompts",
        help="Base output directory (default: bundles/prompts)"
    )
    args = parser.parse_args()

    # Read idea from file or stdin
    if args.idea_file:
        if not os.path.isfile(args.idea_file):
            print(f"ERROR: File not found: {args.idea_file}", file=sys.stderr)
            return 1
        with open(args.idea_file, "r", encoding="utf-8") as f:
            idea = f.read().strip()
    elif not sys.stdin.isatty():
        idea = sys.stdin.read().strip()
    else:
        print("ERROR: Provide idea.txt file or pipe idea via stdin", file=sys.stderr)
        return 1

    if not idea:
        print("ERROR: Idea cannot be empty", file=sys.stderr)
        return 1

    # Build constraints dict
    constraints = {
        "platform": args.platform,
        "camera": args.camera,
        "vibe": args.vibe,
        "session_length": args.session_length,
    }

    # Generate slug
    if args.slug:
        slug = slugify(args.slug)
    else:
        # Use first 40 chars of idea for slug
        slug = slugify(idea[:60])

    # Create output directory
    output_dir = Path(args.output_dir) / slug
    output_dir.mkdir(parents=True, exist_ok=True)

    # Generate and write prompts
    prompts = [
        ("00_MASTER_PROMPT.txt", generate_master_prompt(idea, constraints)),
        ("01_PITCH_ONE_PAGER.txt", generate_pitch_one_pager_prompt(idea, constraints)),
        ("02_SLICE_SPEC.txt", generate_slice_spec_prompt(idea, constraints)),
        ("03_ACT1_LEVEL_GRAPH.txt", generate_level_graph_prompt(idea, constraints)),
        ("04_BUILD_TICKETS.txt", generate_build_tickets_prompt(idea, constraints)),
        ("05_PLAYTEST_SCRIPT.txt", generate_playtest_script_prompt(idea, constraints)),
    ]

    for filename, content in prompts:
        path = output_dir / filename
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print(f"Created: {path}")

    # Write PACK_INPUT.json
    pack_input = {
        "idea": idea,
        "constraints": constraints,
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "slug": slug,
    }
    json_path = output_dir / "PACK_INPUT.json"
    with open(json_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(pack_input, f, indent=2)
    print(f"Created: {json_path}")

    print(f"\nPrompt bundle created at: {output_dir}")
    print(f"Use these prompts with any LLM to generate your pitch pack.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
