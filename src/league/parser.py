"""CSV input parser — converts match result rows into MatchResult objects."""
from __future__ import annotations

import csv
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
    reader = csv.DictReader(source)
    fieldnames = set(reader.fieldnames or [])
    missing_columns = REQUIRED_COLUMNS - fieldnames
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Missing required column(s): {missing}")

    results: list[MatchResult] = []
    for row_number, row in enumerate(reader, start=2):
        raw_home_team = row["home_team"] or ""
        raw_away_team = row["away_team"] or ""

        if not raw_home_team.strip() or not raw_away_team.strip():
            raise ValueError(f"Blank team name on row {row_number}")

        home_team = raw_home_team
        away_team = raw_away_team

        if home_team == away_team:
            raise ValueError(
                f"home and away team are the same on row {row_number}: {home_team!r} (same team)"
            )

        home_goals = _parse_goals(row["home_goals"], "home_goals", row_number)
        away_goals = _parse_goals(row["away_goals"], "away_goals", row_number)
        results.append(
            MatchResult(
                home_team=home_team,
                away_team=away_team,
                home_goals=home_goals,
                away_goals=away_goals,
            )
        )

    return results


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
    with open(path, newline="", encoding="utf-8") as source:
        return parse_csv(source)


def _parse_goals(value: str | None, column: str, row_number: int) -> int:
    try:
        goals = int(value or "")
    except ValueError as exc:
        raise ValueError(f"Invalid {column} on row {row_number}: {value!r}") from exc

    if goals < 0:
        raise ValueError(f"Invalid {column} on row {row_number}: goals cannot be negative")
    return goals
