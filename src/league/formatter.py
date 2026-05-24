"""Output formatter — converts standings to CSV text."""
from __future__ import annotations

import csv
import math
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
    writer = csv.writer(dest)
    writer.writerow(HEADERS)
    for position, standing in enumerate(standings, start=1):
        writer.writerow(
            [
                position,
                standing.team,
                standing.played,
                standing.won,
                standing.drawn,
                standing.lost,
                standing.goals_for,
                standing.goals_against,
                format_goal_average(standing.goal_average),
                standing.points,
            ]
        )


def format_goal_average(ga: float) -> str:
    """Format a goal-average value for CSV output.

    Args:
        ga: The goal average (may be float('inf')).

    Returns:
        ``'inf'`` for infinity, otherwise a string with 3 decimal places.
    """
    if math.isinf(ga):
        return "inf"
    return f"{ga:.3f}"
