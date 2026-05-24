"""Domain models for the league standings calculator."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class MatchResult:
    """A single match result between two teams."""

    home_team: str
    away_team: str
    home_goals: int
    away_goals: int


@dataclass
class TeamStanding:
    """Accumulated statistics for one team across all processed matches."""

    team: str
    played: int = 0
    won: int = 0
    drawn: int = 0
    lost: int = 0
    goals_for: int = 0
    goals_against: int = 0

    @property
    def points(self) -> int:
        """2 pts for a win, 1 for a draw (English First Division 1974/75 rules).

        The 3-points-for-a-win rule was not adopted until 1981/82.
        """
        return self.won * 2 + self.drawn

    @property
    def goal_average(self) -> float:
        """Goals For divided by Goals Against.

        Used as the primary tiebreaker in the English First Division until
        goal difference replaced it in 1976/77.

        Returns:
            float('inf')  if goals_against == 0 and goals_for > 0
                          (perfect defensive record — ranks above all finite averages)
            0.0           if both goals_for and goals_against are 0
            GF / GA       otherwise
        """
        if self.goals_against == 0:
            return float("inf") if self.goals_for > 0 else 0.0
        return self.goals_for / self.goals_against
