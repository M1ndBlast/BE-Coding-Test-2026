"""Command-line entry point for the league standings calculator."""
from __future__ import annotations

import argparse
import sys
from typing import TextIO

from .parser import parse_csv, parse_file
from .calculator import calculate_standings
from .formatter import write_csv


def build_parser() -> argparse.ArgumentParser:
    """Construct and return the argument parser.

    Supports two modes:
        File mode   — ``--input FILE --output FILE``
        Stream mode — reads stdin, writes stdout (default when no flags given)
    """
    p = argparse.ArgumentParser(
        prog="league",
        description="Calculate football league standings from match results.",
    )
    p.add_argument("--input", metavar="FILE", help="Input CSV file (default: stdin)")
    p.add_argument("--output", metavar="FILE", help="Output CSV file (default: stdout)")
    return p


def main(argv: list[str] | None = None) -> int:
    """Main entry point.

    Args:
        argv: Argument list (defaults to sys.argv[1:]).

    Returns:
        Exit code — 0 on success, non-zero on error.
    """
    args = build_parser().parse_args(argv)

    try:
        matches = parse_file(args.input) if args.input else parse_csv(sys.stdin)
        standings = calculate_standings(matches)

        if args.output:
            with open(args.output, "w", newline="", encoding="utf-8") as f:
                write_csv(standings, f)
        else:
            write_csv(standings, sys.stdout)

        return 0

    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
