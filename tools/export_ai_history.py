#!/usr/bin/env python3
"""
tools/export_ai_history.py

Copies the Claude Code conversation history for this project from:

    ~/.claude/projects/<project-slug>/

into:

    ./ai/

Run this once before your final git commit to satisfy the mandatory
"Conversation history" submission requirement.

Usage:
    python tools/export_ai_history.py

Optional:
    python tools/export_ai_history.py --source "C:\\Users\\you\\.claude\\projects\\D-BeCodingTest"
    python tools/export_ai_history.py --keep-existing
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEST_DIR = PROJECT_ROOT / "ai"

IGNORED_PLACEHOLDER_FILES = {
    ".gitkeep",
    ".DS_Store",
    "Thumbs.db",
}


def slugify(path: Path) -> str:
    """Convert an absolute path to the directory slug Claude Code commonly uses.

    Claude Code stores project history under ~/.claude/projects/ using a path-like
    slug. For example:

        D:\\BeCodingTest  ->  D-BeCodingTest
        /home/user/proj   ->  home-user-proj
    """
    raw = str(path.resolve()).replace("\\", "/").replace(":", "")
    slug = re.sub(r"/+", "-", raw).strip("-")
    slug = re.sub(r"-+", "-", slug)
    return slug


def has_real_content(path: Path) -> bool:
    """Return True when a folder contains at least one non-empty real file."""
    if not path.exists():
        return False

    if path.is_file():
        return path.name not in IGNORED_PLACEHOLDER_FILES and path.stat().st_size > 0

    if path.is_dir():
        return any(
            child.is_file()
            and child.name not in IGNORED_PLACEHOLDER_FILES
            and child.stat().st_size > 0
            for child in path.rglob("*")
        )

    return False


def find_history_dir(project_root: Path) -> Path | None:
    """Locate the Claude project history folder for *project_root*."""
    claude_projects = Path.home() / ".claude" / "projects"
    if not claude_projects.exists():
        print("ERROR: ~/.claude/projects/ not found — is Claude Code installed?", file=sys.stderr)
        return None

    slug = slugify(project_root)
    exact_candidate = claude_projects / slug
    if exact_candidate.exists():
        return exact_candidate

    project_name = project_root.name.lower().replace(" ", "")
    matches = [
        p
        for p in claude_projects.iterdir()
        if p.is_dir()
        and project_name in p.name.lower().replace("-", "").replace("_", "")
    ]

    if len(matches) == 1:
        print(f"Using fuzzy match: {matches[0]}")
        return matches[0]

    if len(matches) > 1:
        print("ERROR: Multiple Claude history candidates found:", file=sys.stderr)
        for match in matches:
            print(f"  {match}", file=sys.stderr)
        print("Pass the correct folder explicitly with --source.", file=sys.stderr)
        return None

    print("ERROR: No Claude history folder matched this project.", file=sys.stderr)
    print(f"Expected slug candidate: {exact_candidate}", file=sys.stderr)
    print("Start a Claude Code session in this project or pass --source explicitly.", file=sys.stderr)
    return None


def copy_history(source: Path, dest: Path, keep_existing: bool) -> int:
    """Copy all items from *source* into *dest* and return copied item count."""
    if not source.exists() or not source.is_dir():
        raise FileNotFoundError(f"Source history folder does not exist or is not a directory: {source}")

    if not has_real_content(source):
        raise ValueError(f"Source history folder contains no real files: {source}")

    if dest.exists() and not keep_existing:
        shutil.rmtree(dest)

    dest.mkdir(parents=True, exist_ok=True)

    copied = 0
    for item in sorted(source.iterdir()):
        if item.name in IGNORED_PLACEHOLDER_FILES:
            continue

        dst = dest / item.name

        if item.is_file():
            if item.stat().st_size == 0:
                continue
            shutil.copy2(item, dst)
            print(f"  copied  {item.name}")
            copied += 1

        elif item.is_dir():
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(item, dst, ignore=shutil.ignore_patterns(*IGNORED_PLACEHOLDER_FILES))
            print(f"  copied  {item.name}/")
            copied += 1

    if copied == 0:
        raise ValueError("Claude history folder was found, but no files/directories were copied.")

    if not has_real_content(dest):
        raise ValueError(f"Destination folder still has no real content after copy: {dest}")

    return copied


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Export Claude Code conversation history into ./ai/."
    )
    parser.add_argument(
        "--source",
        type=Path,
        help="Explicit Claude project history folder to copy from.",
    )
    parser.add_argument(
        "--keep-existing",
        action="store_true",
        help="Do not delete ./ai/ before copying. By default ./ai/ is replaced.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    source = args.source.resolve() if args.source else find_history_dir(PROJECT_ROOT)

    print(f"Project root : {PROJECT_ROOT}")
    print(f"Destination  : {DEST_DIR}")
    print(f"Source       : {source if source else 'not found'}")
    print()

    if source is None:
        return 1

    try:
        copied = copy_history(source, DEST_DIR, keep_existing=args.keep_existing)
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print()
    print(f"Done — {copied} item(s) copied into {DEST_DIR}/")
    print("Next: run  python tools/verify_artifacts.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
