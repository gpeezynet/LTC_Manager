#!/usr/bin/env python3
"""
Score a pitch pack against the SliceFoundry schema rubric.

Outputs a score 0-100 with breakdown across 5 dimensions:
- Slice Clarity (0-20)
- Core Loop Integrity (0-20)
- Implementability (0-20)
- Scope Discipline (0-20)
- Playtestability (0-20)

Exits with code 1 if score < threshold (default 70).
"""

import argparse
import os
import re
import sys
from dataclasses import dataclass, field
from typing import List, Tuple

REQUIRED_FILES = [
    "PITCH_ONE_PAGER.md",
    "SLICE_SPEC.md",
    "ACT1_LEVEL_GRAPH.md",
    "BUILD_TICKETS.md",
    "PLAYTEST_SCRIPT.md",
]

FORBIDDEN_KEYWORDS = [
    "open world",
    "economy",
    "currency",
    "crafting",
    "skill tree",
    "multiplayer",
]

NO_WORD_RE = re.compile(r"\bno\b", re.IGNORECASE)


@dataclass
class ScoreResult:
    dimension: str
    score: int
    max_score: int
    notes: List[str] = field(default_factory=list)


def read_text(path: str) -> str:
    if not os.path.isfile(path):
        return ""
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def extract_section(text: str, header: str) -> str:
    """Extract content under a markdown header until the next header of same or higher level."""
    pattern = rf"^(#{{1,3}})\s+{re.escape(header)}\s*$"
    match = re.search(pattern, text, re.MULTILINE | re.IGNORECASE)
    if not match:
        return ""
    level = len(match.group(1))
    start = match.end()
    next_header = re.compile(rf"^#{{{1},{level}}}\s+", re.MULTILINE)
    next_match = next_header.search(text, start)
    end = next_match.start() if next_match else len(text)
    return text[start:end].strip()


def count_words(text: str) -> int:
    return len(text.split())


def has_todo(text: str) -> bool:
    return "TODO" in text


def check_forbidden_in_context(text: str) -> List[str]:
    """Check for forbidden keywords outside of allowed contexts."""
    violations = []
    section = None
    subsection = None

    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("## "):
            section = stripped[3:].strip()
            subsection = None
        elif stripped.startswith("### "):
            subsection = stripped[4:].strip()

        ignore_context = (
            section == "Scope Guardrails"
            or (section == "In / Out of Scope" and subsection == "Out")
        )

        lower_line = line.lower()
        for keyword in FORBIDDEN_KEYWORDS:
            if keyword in lower_line:
                if ignore_context:
                    continue
                if any(m.start() < lower_line.find(keyword) for m in NO_WORD_RE.finditer(line)):
                    continue
                violations.append(keyword)

    return violations


def score_slice_clarity(files: dict) -> ScoreResult:
    """Score Slice Clarity (0-20): Hook, goal, start/end clarity."""
    result = ScoreResult("Slice Clarity", 0, 20)
    score = 20

    one_pager = files.get("PITCH_ONE_PAGER.md", "")
    slice_spec = files.get("SLICE_SPEC.md", "")

    # Check hook
    hook = extract_section(one_pager, "Hook (1 sentence)")
    if not hook or has_todo(hook):
        score -= 5
        result.notes.append("Hook missing or incomplete")
    elif count_words(hook) > 30:
        score -= 2
        result.notes.append("Hook exceeds 30 words")

    # Check slice goal
    goal = extract_section(slice_spec, "Slice Goal")
    if not goal or has_todo(goal):
        score -= 5
        result.notes.append("Slice Goal missing or incomplete")

    # Check start/end
    start_end = extract_section(slice_spec, "Start / End")
    if not start_end or has_todo(start_end):
        score -= 5
        result.notes.append("Start/End missing or incomplete")
    else:
        if "- Start:" not in start_end:
            score -= 2
            result.notes.append("Missing explicit Start: line")
        if "- End:" not in start_end:
            score -= 2
            result.notes.append("Missing explicit End: line")

    # Check objectives
    objectives = extract_section(slice_spec, "Objectives (Player-facing)")
    if not objectives or has_todo(objectives):
        score -= 3
        result.notes.append("Player objectives missing or incomplete")

    result.score = max(0, score)
    return result


def score_core_loop_integrity(files: dict) -> ScoreResult:
    """Score Core Loop Integrity (0-20): Loop clarity, single pressure/progress."""
    result = ScoreResult("Core Loop Integrity", 0, 20)
    score = 20

    one_pager = files.get("PITCH_ONE_PAGER.md", "")
    slice_spec = files.get("SLICE_SPEC.md", "")

    # Check core loop exists
    core_loop = extract_section(one_pager, "Core Loop (10-15 min slice)")
    if not core_loop or has_todo(core_loop):
        score -= 8
        result.notes.append("Core Loop missing or incomplete")
    else:
        action_verbs = ["run", "jump", "shoot", "collect", "deliver", "traverse",
                        "interact", "open", "pick", "choose", "reach", "use", "move",
                        "explore", "escape", "solve", "find", "build", "defend", "attack"]
        if not any(verb in core_loop.lower() for verb in action_verbs):
            score -= 3
            result.notes.append("Core loop lacks clear action verbs")

    # Check single pressure system
    pressure = extract_section(slice_spec, "Pressure System (one)")
    if not pressure or has_todo(pressure):
        score -= 5
        result.notes.append("Pressure System missing or incomplete")

    # Check single progress metric
    progress = extract_section(slice_spec, "Progress Metric (one)")
    if not progress or has_todo(progress):
        score -= 5
        result.notes.append("Progress Metric missing or incomplete")

    # Check fail states
    fail_states = extract_section(slice_spec, "Fail States")
    if not fail_states or has_todo(fail_states):
        score -= 2
        result.notes.append("Fail States missing or incomplete")

    result.score = max(0, score)
    return result


def score_implementability(files: dict) -> ScoreResult:
    """Score Implementability (0-20): Tickets, DoD, location count, interactions."""
    result = ScoreResult("Implementability", 0, 20)
    score = 20

    build_tickets = files.get("BUILD_TICKETS.md", "")
    level_graph = files.get("ACT1_LEVEL_GRAPH.md", "")

    # Check all 5 tickets exist
    required_tickets = ["T01", "T02", "T03", "T04", "T05"]
    for ticket in required_tickets:
        if f"## {ticket}" not in build_tickets:
            score -= 2
            result.notes.append(f"Missing ticket {ticket}")

    # Check DoD blocks
    dod_count = build_tickets.count("**DoD**")
    if dod_count < 5:
        score -= (5 - dod_count)
        result.notes.append(f"Only {dod_count}/5 DoD blocks found")

    # Check DoD has content (bullet points)
    dod_sections = re.findall(r"\*\*DoD\*\*\s*\n((?:[-*]\s+.+\n?)+)", build_tickets)
    for i, dod in enumerate(dod_sections):
        bullets = [l for l in dod.strip().split("\n") if l.strip().startswith(("-", "*"))]
        if len(bullets) < 2:
            score -= 1
            result.notes.append(f"DoD {i+1} has fewer than 2 bullet points")

    # Check locations count
    locations = extract_section(level_graph, "Locations (6-10)")
    if locations:
        loc_matches = re.findall(r"L\d{2}_", locations)
        loc_count = len(loc_matches)
        if loc_count < 6:
            score -= 3
            result.notes.append(f"Only {loc_count} locations (need 6-10)")
        elif loc_count > 10:
            score -= 2
            result.notes.append(f"{loc_count} locations exceeds max of 10")
    else:
        score -= 4
        result.notes.append("Locations section missing")

    # Check anchors
    anchors = extract_section(level_graph, "Anchor Registry (minimum)")
    if anchors:
        if "A_SPAWN_START" not in anchors:
            score -= 1
            result.notes.append("Missing A_SPAWN_START anchor")
        if "A_SLICE_END" not in anchors:
            score -= 1
            result.notes.append("Missing A_SLICE_END anchor")
    else:
        score -= 2
        result.notes.append("Anchor Registry missing")

    result.score = max(0, score)
    return result


def score_scope_discipline(files: dict) -> ScoreResult:
    """Score Scope Discipline (0-20): No forbidden mechanics, guardrails explicit."""
    result = ScoreResult("Scope Discipline", 0, 20)
    score = 20

    one_pager = files.get("PITCH_ONE_PAGER.md", "")
    slice_spec = files.get("SLICE_SPEC.md", "")

    # Check for forbidden mechanics violations
    all_text = "\n".join(files.values())
    violations = check_forbidden_in_context(all_text)
    if violations:
        unique_violations = list(set(violations))
        penalty = min(10, len(unique_violations) * 3)
        score -= penalty
        result.notes.append(f"Forbidden mechanics found: {', '.join(unique_violations)}")

    # Check scope guardrails section exists
    guardrails = extract_section(one_pager, "Scope Guardrails")
    if not guardrails:
        score -= 4
        result.notes.append("Scope Guardrails section missing")

    # Check In/Out of Scope
    in_out = extract_section(slice_spec, "In / Out of Scope")
    if not in_out:
        score -= 4
        result.notes.append("In/Out of Scope section missing")
    else:
        if "### In" not in slice_spec:
            score -= 2
            result.notes.append("Missing ### In subsection")
        if "### Out" not in slice_spec:
            score -= 2
            result.notes.append("Missing ### Out subsection")

    # Check for TODO in scope sections
    if guardrails and has_todo(guardrails):
        score -= 2
        result.notes.append("Scope Guardrails has TODO")

    result.score = max(0, score)
    return result


def score_playtestability(files: dict) -> ScoreResult:
    """Score Playtestability (0-20): Script runnable, steps specific, outcomes measurable."""
    result = ScoreResult("Playtestability", 0, 20)
    score = 20

    playtest = files.get("PLAYTEST_SCRIPT.md", "")

    # Check setup
    setup = extract_section(playtest, "Setup")
    if not setup or has_todo(setup):
        score -= 4
        result.notes.append("Setup section missing or incomplete")

    # Check step-by-step run
    steps = extract_section(playtest, "Step-by-step Run")
    if not steps or has_todo(steps):
        score -= 6
        result.notes.append("Step-by-step Run missing or incomplete")
    else:
        numbered_steps = re.findall(r"^\d+\.", steps, re.MULTILINE)
        if len(numbered_steps) < 5:
            score -= 3
            result.notes.append(f"Only {len(numbered_steps)} steps (need at least 5)")

    # Check expected outcomes
    outcomes = extract_section(playtest, "Expected Outcomes")
    if not outcomes or has_todo(outcomes):
        score -= 4
        result.notes.append("Expected Outcomes missing or incomplete")

    # Check bug buckets
    buckets = extract_section(playtest, "Bug Buckets")
    if not buckets:
        score -= 4
        result.notes.append("Bug Buckets section missing")
    else:
        required_buckets = ["Blocker", "Major", "Minor"]
        for bucket in required_buckets:
            if bucket not in buckets:
                score -= 1
                result.notes.append(f"Missing {bucket} bug bucket")

    result.score = max(0, score)
    return result


def score_pack(pack_dir: str) -> Tuple[int, List[ScoreResult]]:
    """Score a complete pitch pack and return total score and breakdown."""
    files = {}
    for filename in REQUIRED_FILES:
        path = os.path.join(pack_dir, filename)
        files[filename] = read_text(path)

    results = [
        score_slice_clarity(files),
        score_core_loop_integrity(files),
        score_implementability(files),
        score_scope_discipline(files),
        score_playtestability(files),
    ]

    total = sum(r.score for r in results)
    return total, results


def main():
    parser = argparse.ArgumentParser(
        description="Score a pitch pack against the SliceFoundry schema rubric."
    )
    parser.add_argument("pack_dir", help="Path to the pitch pack directory")
    parser.add_argument(
        "--threshold", "-t",
        type=int,
        default=70,
        help="Minimum passing score (default: 70)"
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Only output the total score"
    )
    parser.add_argument(
        "--json", "-j",
        action="store_true",
        help="Output results as JSON"
    )
    args = parser.parse_args()

    if not os.path.isdir(args.pack_dir):
        print(f"ERROR: Not a directory: {args.pack_dir}", file=sys.stderr)
        return 2

    # Check required files exist
    missing = []
    for filename in REQUIRED_FILES:
        path = os.path.join(args.pack_dir, filename)
        if not os.path.isfile(path):
            missing.append(filename)

    if missing:
        print(f"ERROR: Missing required files: {', '.join(missing)}", file=sys.stderr)
        return 2

    total, results = score_pack(args.pack_dir)

    if args.json:
        import json
        output = {
            "pack": args.pack_dir,
            "total_score": total,
            "threshold": args.threshold,
            "passed": total >= args.threshold,
            "breakdown": [
                {
                    "dimension": r.dimension,
                    "score": r.score,
                    "max": r.max_score,
                    "notes": r.notes
                }
                for r in results
            ]
        }
        print(json.dumps(output, indent=2))
    elif args.quiet:
        print(total)
    else:
        pack_name = os.path.basename(os.path.normpath(args.pack_dir))
        print(f"\n{'='*60}")
        print(f"PITCH PACK SCORE: {pack_name}")
        print(f"{'='*60}\n")

        for r in results:
            status = "PASS" if r.score >= r.max_score * 0.7 else "WARN" if r.score >= r.max_score * 0.5 else "FAIL"
            print(f"{r.dimension:.<30} {r.score:>2}/{r.max_score} [{status}]")
            for note in r.notes:
                print(f"    - {note}")

        print(f"\n{'-'*60}")
        status = "PASS" if total >= args.threshold else "FAIL"
        print(f"TOTAL: {total}/100 (threshold: {args.threshold}) [{status}]")
        print(f"{'='*60}\n")

    if total < args.threshold:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
