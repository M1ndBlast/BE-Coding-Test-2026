"""Output formatter — converts standings to CSV text."""
from __future__ import annotations

import csv
from typing import TextIO

from .models import TeamStanding

HEADERS = ["Pos", "Team", "P", "W", "D", "L", "F", "A", "GA", "Pts"]


def write_csv(standings: list[TeamStanding], dest: TextIO) -> None:
    """Write the standings table as CSV to *dest*.

    Columns (in order): Pos, Team, P, W, D, L, F, A, GA, Pts
    Goal average is formatted to 3 decimal places (e.g. ``2.143``).
    ``float('inf')`` is written as ``inf``.

    Args:
        standings: Ordered standings list, position 1 first.
        dest:      Any writable text stream (open file, sys.stdout, StringIO).
    """
    raise NotImplementedError


def format_goal_average(ga: float) -> str:
    """Format a goal-average value for CSV output.

    Args:
        ga: The goal average (may be float('inf')).

    Returns:
        ``'inf'`` for infinity, otherwise a string with 3 decimal places.
    """
    raise NotImplementedError
