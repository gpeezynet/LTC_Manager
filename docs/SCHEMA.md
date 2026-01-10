# SliceFoundry Pitch Pack Schema

This document defines the **required sections and field constraints** for each of the 5 pitch-pack files. All packs must conform to this schema to pass validation and scoring.

---

## Forbidden Mechanics

The following mechanics are **strictly forbidden** in any pitch pack (except when explicitly listed under "Out of Scope" or "Scope Guardrails"):

- Open world
- Economy / currency
- Crafting / crafting tree
- Skill tree / skill points
- Multiplayer / co-op

---

## 1. PITCH_ONE_PAGER.md

**Purpose:** High-level game concept overview for stakeholders.

### Required Sections

| Section | Constraint |
|---------|------------|
| `## Hook (1 sentence)` | Single sentence, max 30 words. Must convey core tension/action. |
| `## Player Fantasy` | 1-2 sentences describing what the player *feels* like. |
| `## Core Loop (10-15 min slice)` | Bullet list or sentence describing the repeatable action cycle. Must be completable in 10-15 minutes. |
| `## Differentiators` | 1-3 bullet points or sentences explaining unique value. |
| `## Target Platform` | Must specify at least one platform (PC, console, mobile, etc.). |
| `## Comparables + Why We Win` | Reference 1-3 existing games and explain differentiation. |
| `## Scope Guardrails` | Must list forbidden mechanics as exclusions. |

### Validation Rules
- No `TODO` markers allowed in final pack
- Hook must be non-empty and under 30 words
- Core loop must reference at least one player action verb

---

## 2. SLICE_SPEC.md

**Purpose:** Vertical slice contract defining exactly what the prototype demonstrates.

### Required Sections

| Section | Constraint |
|---------|------------|
| `## Slice Goal` | 1-2 sentences stating what the slice proves. |
| `## Start / End` | Must have `- Start:` and `- End:` lines with specific locations/states. |
| `## Objectives (Player-facing)` | Clear goal statement the player understands. |
| `## Pressure System (one)` | Exactly ONE pressure mechanic (timer, meter, threat, etc.). |
| `## Progress Metric (one)` | Exactly ONE countable progress indicator. |
| `## Fail States` | At least one explicit failure condition. |
| `## In / Out of Scope` | Must have `### In` and `### Out` subsections. Out must list forbidden mechanics. |

### Validation Rules
- Only ONE pressure system allowed
- Only ONE progress metric allowed
- Must define at least one fail state
- Out of Scope must explicitly exclude forbidden mechanics

---

## 3. ACT1_LEVEL_GRAPH.md

**Purpose:** Level design blueprint with locations, anchors, and topology.

### Required Sections

| Section | Constraint |
|---------|------------|
| `## Locations (6-10)` | List of 6-10 locations with `L##_` prefix naming convention. |
| `## Anchor Registry (minimum)` | Must include `A_SPAWN_START` and `A_SLICE_END` anchors. |
| `## Topology (Mermaid)` | Valid Mermaid `graph TD` diagram showing location connections. |

### Validation Rules
- Minimum 6 locations, maximum 10
- Location IDs must follow `L##_` pattern (e.g., `L01_Trailhead`)
- Anchor registry must have spawn and end points
- Mermaid graph must be parseable and reference defined locations

---

## 4. BUILD_TICKETS.md

**Purpose:** Ordered implementation phases with clear Definition of Done.

### Required Sections

| Section | Constraint |
|---------|------------|
| `## T01 - Slice Skeleton` | Must include `**DoD**` with traversal requirements. |
| `## T02 - Interactions (3-5 max)` | Must include `**DoD**` with interaction requirements. |
| `## T03 - Pressure System (one meter)` | Must include `**DoD**` with meter/trigger requirements. |
| `## T04 - Progress Metric (one meter)` | Must include `**DoD**` with progress update requirements. |
| `## T05 - Playtest Support` | Must include `**DoD**` with debug/HUD requirements. |

### Validation Rules
- All 5 ticket phases required (T01-T05)
- Each ticket must have a `**DoD**` (Definition of Done) block
- DoD must contain at least 2 bullet points
- T02 must not exceed 5 interactions

---

## 5. PLAYTEST_SCRIPT.md

**Purpose:** Step-by-step 10-15 minute playtest procedure.

### Required Sections

| Section | Constraint |
|---------|------------|
| `## Setup` | Initial state description (location, meters, inventory). |
| `## Step-by-step Run` | Numbered list with minimum 5 steps. |
| `## Expected Outcomes` | Bullet list of success criteria. |
| `## Bug Buckets` | Must define Blocker, Major, Minor categories. |

### Validation Rules
- Setup must specify starting location and meter states
- Step-by-step must have at least 5 numbered steps
- Bug buckets must include all three severity levels

---

## Scoring Rubric (0-100)

Each pack is scored across 5 dimensions, each worth 0-20 points:

### Slice Clarity (0-20)
- **20:** Hook is punchy, goal is crystal clear, start/end are unambiguous
- **15:** Minor ambiguity in goal or boundaries
- **10:** Goal present but vague, unclear what player does
- **5:** Multiple goals or scope unclear
- **0:** No clear slice definition

### Core Loop Integrity (0-20)
- **20:** Loop is tight, repeatable, fits 10-15 min, single pressure/progress
- **15:** Loop clear but timing may be off, systems are correct
- **10:** Loop exists but has >1 pressure or progress system
- **5:** Loop unclear or exceeds scope constraints
- **0:** No identifiable core loop

### Implementability (0-20)
- **20:** All tickets have clear DoD, interactions <=5, locations 6-10
- **15:** Tickets complete but DoD slightly vague
- **10:** Missing DoD items or interaction count unclear
- **5:** Tickets incomplete or exceed constraints
- **0:** No build tickets or unusable

### Scope Discipline (0-20)
- **20:** No forbidden mechanics, guardrails explicit, out-of-scope clear
- **15:** Minor scope creep hints but guardrails present
- **10:** Missing explicit exclusions or hints at forbidden mechanics
- **5:** Contains forbidden mechanics or open-ended scope
- **0:** Violates multiple scope constraints

### Playtestability (0-20)
- **20:** Script is runnable, steps are specific, outcomes measurable
- **15:** Script complete but some steps vague
- **10:** Script present but missing setup or outcomes
- **5:** Partial script, not runnable as-is
- **0:** No playtest script

---

## Passing Threshold

- **Default pass threshold:** 70/100
- **Recommended for production:** 80/100
- **Gold standard:** 90/100

Packs scoring below 70 should not proceed to implementation without revision.
