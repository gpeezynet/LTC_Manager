# ProgramFoundry

A specification factory that transforms program ideas into structured, actionable build plans.

## What It Does

ProgramFoundry takes a software idea (even a vague one) and produces a complete specification pack that you or an AI can use to build the software. Think of it as turning "I want a todo app" into a detailed blueprint with architecture, API design, build tickets, and test plans.

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Idea.md   │────▶│  Spec Pack  │────▶│   Build!    │
│  (freeform) │     │ (6 files)   │     │  (or AI)    │
└─────────────┘     └─────────────┘     └─────────────┘
```

## Output: The Spec Pack

Every spec pack contains 6 files:

| File | What It Answers |
|------|-----------------|
| `CONCEPT.md` | What problem? For whom? How do we know it works? |
| `ARCHITECTURE.md` | What are the pieces? How do they connect? |
| `API_SPEC.md` | What are the interfaces? Data shapes? |
| `BUILD_TICKETS.md` | What to build, in what order? |
| `TEST_PLAN.md` | How do we verify it works? |
| `TECH_STACK.md` | What technologies? Why? |

---

## How to Use

### Method 1: Manual (Start from Template)

Create a new spec by copying the template and filling it in:

```bash
# From the repository root
cp -r docs/programs/_TEMPLATE docs/programs/my_project

# Edit each file
# Replace all TODO markers with real content
```

**Tips for filling templates:**
- Start with `CONCEPT.md` - nail down the problem first
- Be specific, not generic ("users can log in" → "users authenticate via email magic link")
- Every TODO you leave is a decision you're deferring
- BUILD_TICKETS.md should have tasks a developer can start immediately

### Method 2: AI-Assisted (Feed to LLM)

Give an LLM your idea and the templates:

```
I want to build [your idea].

Please fill out these specification templates for me:
[paste contents of each template file]

Be specific and actionable. No TODO markers in your output.
```

### Method 3: CLI (Coming Soon)

```bash
# Create new spec from template
programfoundry new my_project

# Validate a spec (check for TODOs, missing sections)
programfoundry validate docs/programs/my_project

# Score quality (0-100)
programfoundry score docs/programs/my_project

# Generate spec from idea file using LLM
programfoundry draft idea.md -o docs/programs/my_project
```

---

## Writing Good Specs

### CONCEPT.md - Nail the Problem

❌ Bad:
```markdown
## Problem Statement
Users need a better way to manage tasks.
```

✅ Good:
```markdown
## Problem Statement
Freelancers juggle multiple clients but lose track of billable hours
because switching between time trackers and task lists breaks their flow.
```

### ARCHITECTURE.md - Show the Pieces

❌ Bad:
```markdown
## Components
- Frontend
- Backend
- Database
```

✅ Good:
```markdown
## Components

### Timer Service
- **Responsibility**: Track active time entries, handle start/stop/pause
- **Inputs**: User actions (start timer, stop timer, switch task)
- **Outputs**: Time entry records with duration
- **Dependencies**: Auth service (user identity), Task service (task context)
```

### BUILD_TICKETS.md - Make It Actionable

❌ Bad:
```markdown
### T1.1: Build the backend
- [ ] Create API
- **DoD**: Backend works
```

✅ Good:
```markdown
### T1.1: Timer Start/Stop Endpoint
- [ ] POST /api/timer/start - creates time entry, returns entry ID
- [ ] POST /api/timer/stop - closes active entry, calculates duration
- [ ] Add validation: only one active timer per user
- **DoD**: Can start timer, stop timer, see duration via API calls
- **Acceptance Criteria**:
  - [ ] Starting timer when one is active returns 409 Conflict
  - [ ] Stopping with no active timer returns 404
  - [ ] Duration calculated correctly across midnight
```

---

## Quality Checklist

Before considering a spec "done":

- [ ] **No TODO markers** - Every section filled with real content
- [ ] **Problem is specific** - Could explain it to a stranger in 30 seconds
- [ ] **Architecture connects** - Components in ARCHITECTURE.md appear in API_SPEC.md
- [ ] **Tickets are atomic** - Each ticket is 1-3 days of work max
- [ ] **DoD is binary** - Can answer "is this done?" with yes/no
- [ ] **Tests trace to tickets** - Every acceptance criterion has a test case

---

## Example Workflow

### 1. Start with an idea

```markdown
# idea.md
I want a CLI tool that watches a directory for new screenshots
and automatically uploads them to S3, returning a shareable URL
that's copied to clipboard. Should work on Mac and Linux.
```

### 2. Generate or fill the spec

Use templates manually or ask an LLM to fill them.

### 3. Validate

Check for completeness:
- All sections filled?
- No TODOs remaining?
- Architecture matches API?

### 4. Build from BUILD_TICKETS.md

Start with Phase 0 (setup), then Phase 1 (core), etc. Each ticket has clear tasks and DoD.

### 5. Verify with TEST_PLAN.md

Use the test cases to verify implementation.

---

## File Locations

```
docs/programs/
├── _TEMPLATE/              # Start here - copy this
│   ├── CONCEPT.md
│   ├── ARCHITECTURE.md
│   ├── API_SPEC.md
│   ├── BUILD_TICKETS.md
│   ├── TEST_PLAN.md
│   └── TECH_STACK.md
├── my_project/             # Your specs go here
└── example_screenshot_cli/ # Example (if available)
```

---

## Relationship to SliceFoundry

ProgramFoundry is the software equivalent of SliceFoundry (which creates game pitch packs). They share:

- Configuration management
- Rich console output
- History tracking
- LLM client abstraction

Both can eventually share a common "Foundry" core.

---

## Status

**Current**: Templates and scaffolding complete. Manual workflow works.

**Next**: CLI commands, scoring system, LLM integration.

See [ROADMAP.md](./ROADMAP.md) for the full implementation plan.
