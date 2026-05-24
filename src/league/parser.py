"""CSV input parser — converts match result rows into MatchResult objects."""
from __future__ import annotations

import csv
import sys
from typing import TextIO

from .models import MatchResult

REQUIRED_COLUMNS = {"home_team", "away_team", "home_goals", "away_goals"}


def parse_csv(source: TextIO) -> list[MatchResult]:
    """Parse CSV input into a list of MatchResult objects.

    Expected header (order-independent):
        home_team,away_team,home_goals,away_goals

    Args:
        source: Any text stream (open file, sys.stdin, io.StringIO).

    Returns:
        List of MatchResult, one per data row. Empty list if no data rows.

    Raises:
        ValueError: If required columns are missing, goal values are not
                    non-negative integers, or a team name is blank.
    """
    raise NotImplementedError


def parse_file(path: str) -> list[MatchResult]:
    """Open *path* and parse it as a match results CSV.

    Args:
        path: Filesystem path to the input CSV.

    Returns:
        List of MatchResult.

    Raises:
        FileNotFoundError: If the path does not exist.
        ValueError: Propagated from parse_csv on bad data.
    """
    raise NotImplementedError
