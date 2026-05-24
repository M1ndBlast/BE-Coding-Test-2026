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
    raise NotImplementedError


def main(argv: list[str] | None = None) -> int:
    """Main entry point.

    Args:
        argv: Argument list (defaults to sys.argv[1:]).

    Returns:
        Exit code — 0 on success, non-zero on error.
    """
    raise NotImplementedError


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
