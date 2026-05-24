#!/usr/bin/env python3
"""
tools/export_ai_history.py

Copies the Claude Code conversation history for this project from
    ~/.claude/projects/<project-slug>/
into
    ./ai/

Run this once before your final git commit to satisfy the "Conversation history"
submission requirement.

Usage:
    python tools/export_ai_history.py
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEST_DIR = PROJECT_ROOT / "ai"


def slugify(path: Path) -> str:
    """Convert an absolute path to the directory slug Claude Code uses.

    Claude replaces path separators (/ and \\) and colons with hyphens,
    then collapses consecutive hyphens.

    Example:
        D:\\BeCodingTest  →  D-BeCodingTest
        /home/user/proj  →  home-user-proj
    """
    raw = str(path).replace("\\", "/").replace(":", "")
    slug = re.sub(r"/+", "-", raw).strip("-")
    slug = re.sub(r"-+", "-", slug)
    return slug


def find_history_dir() -> Path | None:
    """Locate the Claude project history folder for PROJECT_ROOT."""
    claude_projects = Path.home() / ".claude" / "projects"
    if not claude_projects.exists():
        print(f"  ! ~/.claude/projects/ not found — is Claude Code installed?", file=sys.stderr)
        return None

    # Exact slug match first
    slug = slugify(PROJECT_ROOT)
    candidate = claude_projects / slug
    if candidate.exists():
        return candidate

    # Fuzzy fallback: any folder whose name contains the project directory name
    project_name = PROJECT_ROOT.name.lower().replace(" ", "")
    matches = [
        p for p in claude_projects.iterdir()
        if p.is_dir() and project_name in p.name.lower().replace("-", "").replace("_", "")
    ]

    if len(matches) == 1:
        print(f"  ~ Using fuzzy match: {matches[0].name}")
        return matches[0]

    if len(matches) > 1:
        print("  ! Multiple candidate folders found:", file=sys.stderr)
        for m in matches:
            print(f"      {m}", file=sys.stderr)
        print("  Specify the correct one by editing PROJECT_ROOT in this script.", file=sys.stderr)

    return None


def main() -> int:
    print(f"Project root : {PROJECT_ROOT}")
    print(f"Destination  : {DEST_DIR}")
    print()

    history_dir = find_history_dir()
    if history_dir is None:
        print("ERROR: Could not locate Claude project history.", file=sys.stderr)
        print("       Start a Claude Code session in this project first.", file=sys.stderr)
        return 1

    print(f"Source       : {history_dir}")
    print()

    DEST_DIR.mkdir(exist_ok=True)

    copied = 0
    for item in sorted(history_dir.iterdir()):
        dst = DEST_DIR / item.name
        if item.is_file():
            shutil.copy2(item, dst)
            print(f"  copied  {item.name}")
            copied += 1
        elif item.is_dir():
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(item, dst)
            print(f"  copied  {item.name}/")
            copied += 1

    print()
    print(f"Done — {copied} item(s) copied into {DEST_DIR}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
