#!/usr/bin/env python3
"""
tools/verify_artifacts.py

Checks that the mandatory submission artifacts are present and meaningful.

This script is intentionally stricter than a simple "does the path exist?" check:
- .gitkeep / .DS_Store do NOT count as real content.
- ai/ and .claude/ must contain at least one real non-empty file.
- AI_REFLECTION.md must not still contain placeholder text.

Usage:
    python tools/verify_artifacts.py
"""
from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Files that exist only to force Git to track a directory. They should not count
# as evidence for the AI collaboration artifacts.
IGNORED_PLACEHOLDER_FILES = {
    ".gitkeep",
    ".DS_Store",
    "Thumbs.db",
}

# Directories that should never be considered meaningful artifact content.
IGNORED_DIRS = {
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".git",
}

# (relative path, description, must_have_real_content)
REQUIRED: list[tuple[str, str, bool]] = [
    ("README.md", "Setup and run instructions", True),
    ("CLAUDE.md", "Project instructions for AI", True),
    ("AI_REFLECTION.md", "AI collaboration reflection", True),
    (".claude", "Claude Code session data folder", True),
    ("ai", "Conversation history exports", True),
    ("data/input/results_week1_10.csv", "Match results input CSV", True),
    ("data/output/expected_standings_week10.csv", "Expected standings CSV", True),
]

PLACEHOLDER_STRINGS = [
    "_To be completed",
    "<!-- Write your reflection",
    "Write your reflection here",
    "TODO",
    "TBD",
]

OPTIONAL_WARNINGS = [
    ("BE Coding Test 2026.pdf", "Consider removing the coding-test PDF from the public repository."),
    (".pytest_cache", "Remove pytest cache before final commit."),
    (".pytest-tmp", "Remove pytest temp folder before final commit."),
    (".pytest-tmprun", "Remove pytest temp folder before final commit."),
]


def is_ignored_path(path: Path) -> bool:
    """Return True if *path* is an ignorable placeholder/cache path."""
    if path.name in IGNORED_PLACEHOLDER_FILES:
        return True
    return any(part in IGNORED_DIRS for part in path.parts)


def is_placeholder_file(path: Path) -> bool:
    """Return True if a text file still contains obvious placeholder text."""
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        # Binary files can be valid Claude artifacts.
        return False
    except OSError:
        return False

    return any(marker in text for marker in PLACEHOLDER_STRINGS)


def has_real_content(path: Path) -> bool:
    """Return True if *path* exists and contains meaningful content.

    For files:
        - must be non-empty
        - must not be an ignored placeholder file
        - must not contain known placeholder text

    For directories:
        - must contain at least one real non-empty file somewhere below it
        - .gitkeep and cache files do not count
    """
    if not path.exists():
        return False

    if path.is_file():
        if is_ignored_path(path):
            return False
        if path.stat().st_size == 0:
            return False
        if is_placeholder_file(path):
            return False
        return True

    if path.is_dir():
        for child in path.rglob("*"):
            if child.is_file() and has_real_content(child):
                return True
        return False

    return False


def describe_status(path: Path, must_have_real_content: bool) -> tuple[str, str | None]:
    """Return display status and optional issue message for one required path."""
    if not path.exists():
        return "✗ MISSING ", "Missing"

    if must_have_real_content and not has_real_content(path):
        if path.is_dir():
            return "⚠ EMPTY   ", "Missing real content"
        if path.is_file() and is_placeholder_file(path):
            return "⚠ DRAFT   ", "Placeholder not filled"
        return "⚠ EMPTY   ", "Empty or invalid"

    if path.is_file() and is_placeholder_file(path):
        return "⚠ DRAFT   ", "Placeholder not filled"

    return "✓ OK      ", None


def main() -> int:
    print("=" * 68)
    print("  AI Collaboration Artifacts — Submission Checklist")
    print("=" * 68)
    print(f"Project root: {PROJECT_ROOT}")
    print()

    issues: list[str] = []

    for rel_path, description, must_have_real_content in REQUIRED:
        path = PROJECT_ROOT / rel_path
        status, issue = describe_status(path, must_have_real_content)

        print(f"  {status}  {rel_path:<45}  {description}")

        if issue:
            issues.append(f"{issue}: {rel_path}")

    print()

    warnings: list[str] = []
    for rel_path, message in OPTIONAL_WARNINGS:
        path = PROJECT_ROOT / rel_path
        if path.exists():
            warnings.append(f"{rel_path}: {message}")

    if warnings:
        print("Warnings:")
        for warning in warnings:
            print(f"  • {warning}")
        print()

    if issues:
        print(f"INCOMPLETE — {len(issues)} issue(s) found:")
        for issue in issues:
            print(f"  • {issue}")
        print()
        print("Fix the above, then re-run:")
        print("  python tools/verify_artifacts.py")
        return 1

    print("All required artifacts contain real content. Submission checklist passed ✓")
    return 0


if __name__ == "__main__":
    sys.exit(main())
