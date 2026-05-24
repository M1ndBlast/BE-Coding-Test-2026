#!/usr/bin/env python3
"""
tools/verify_artifacts.py

Checks that all mandatory AI collaboration artifacts are present and non-empty.
Exits with code 0 if the submission is complete, 1 if anything is missing.

Usage:
    python tools/verify_artifacts.py
"""
from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# (relative path, description, must_be_non_empty)
REQUIRED: list[tuple[str, str, bool]] = [
    ("README.md",        "Setup and run instructions",         True),
    ("CLAUDE.md",        "Project instructions for AI",        True),
    ("AI_REFLECTION.md", "AI collaboration reflection",        True),
    (".claude",          "Claude Code session data folder",    False),
    ("ai",               "Conversation history exports",       True),
    ("data/input/results_week1_10.csv",         "Match results input CSV",  True),
    ("data/output/expected_standings_week10.csv","Expected standings CSV",  True),
]

PLACEHOLDER_STRINGS = [
    "_To be completed",
    "<!-- Write your reflection",
]


def is_placeholder(path: Path) -> bool:
    """Return True if a file exists but still contains only placeholder text."""
    try:
        text = path.read_text(encoding="utf-8")
        return any(marker in text for marker in PLACEHOLDER_STRINGS)
    except Exception:
        return False


def main() -> int:
    print("=" * 55)
    print("  AI Collaboration Artifacts — Submission Checklist")
    print("=" * 55)
    print()

    issues: list[str] = []

    for rel_path, description, must_be_non_empty in REQUIRED:
        path = PROJECT_ROOT / rel_path
        exists = path.exists()

        if not exists:
            status = "✗ MISSING "
            issues.append(f"Missing: {rel_path}")
        elif must_be_non_empty and path.is_dir() and not any(path.iterdir()):
            status = "⚠ EMPTY   "
            issues.append(f"Empty directory: {rel_path}")
        elif path.is_file() and is_placeholder(path):
            status = "⚠ DRAFT   "
            issues.append(f"Placeholder not filled: {rel_path}")
        else:
            status = "✓ OK      "

        print(f"  {status}  {rel_path:<45}  {description}")

    print()

    if issues:
        print(f"INCOMPLETE — {len(issues)} issue(s) found:")
        for issue in issues:
            print(f"  • {issue}")
        print()
        print("Fix the above, then re-run:  python tools/verify_artifacts.py")
        return 1

    print("All artifacts present. Submission is complete ✓")
    return 0


if __name__ == "__main__":
    sys.exit(main())
