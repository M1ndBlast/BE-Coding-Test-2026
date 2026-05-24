"""League standings engine — pure calculation logic, no I/O."""
from __future__ import annotations

from .models import MatchResult, TeamStanding


def calculate_standings(matches: list[MatchResult]) -> list[TeamStanding]:
    """Calculate and rank league standings from a list of match results.

    Ranking rules (English First Division 1974/75):
        1. Points descending          (Win=2, Draw=1, Loss=0)
        2. Goal Average descending    (Goals For ÷ Goals Against)
        3. Goals For descending
        4. Team name ascending        (alphabetical, case-sensitive)

    Args:
        matches: All match results to include. May be empty.

    Returns:
        Ordered list of TeamStanding, highest-ranked team first.
        Returns an empty list if *matches* is empty.
    """
    return sorted(_accumulate(matches).values(), key=_sort_key)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _accumulate(matches: list[MatchResult]) -> dict[str, TeamStanding]:
    """Build a {team_name: TeamStanding} mapping from raw results."""
    standings: dict[str, TeamStanding] = {}

    for match in matches:
        home = standings.setdefault(match.home_team, TeamStanding(team=match.home_team))
        away = standings.setdefault(match.away_team, TeamStanding(team=match.away_team))

        home.played += 1
        away.played += 1

        home.goals_for += match.home_goals
        home.goals_against += match.away_goals
        away.goals_for += match.away_goals
        away.goals_against += match.home_goals

        if match.home_goals > match.away_goals:
            home.won += 1
            away.lost += 1
        elif match.home_goals < match.away_goals:
            away.won += 1
            home.lost += 1
        else:
            home.drawn += 1
            away.drawn += 1

    return standings


def _sort_key(standing: TeamStanding) -> tuple:
    """Return a sort key that imposes the 1974/75 ranking order.

    Python's sort is ascending, so numeric fields that rank higher when
    *larger* are negated.
    """
    return (
        -standing.points,
        -standing.goal_average,
        -standing.goals_for,
        standing.team,
    )
