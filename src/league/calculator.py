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
    raise NotImplementedError


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _accumulate(matches: list[MatchResult]) -> dict[str, TeamStanding]:
    """Build a {team_name: TeamStanding} mapping from raw results."""
    raise NotImplementedError


def _sort_key(standing: TeamStanding) -> tuple:
    """Return a sort key that imposes the 1974/75 ranking order.

    Python's sort is ascending, so numeric fields that rank higher when
    *larger* are negated.
    """
    raise NotImplementedError
