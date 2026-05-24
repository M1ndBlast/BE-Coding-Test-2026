"""Tests for league.calculator."""
from __future__ import annotations

import pytest

from league.calculator import calculate_standings
from league.models import MatchResult, TeamStanding


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def match(home: str, away: str, hg: int, ag: int) -> MatchResult:
    return MatchResult(home_team=home, away_team=away, home_goals=hg, away_goals=ag)


def standing(standings: list[TeamStanding], team: str) -> TeamStanding:
    for s in standings:
        if s.team == team:
            return s
    raise KeyError(f"{team!r} not found in standings")


# ---------------------------------------------------------------------------
# Points system (2W / 1D / 0L)
# ---------------------------------------------------------------------------

class TestPointsSystem:
    def test_win_awards_two_points(self):
        result = calculate_standings([match("A", "B", 2, 0)])
        assert standing(result, "A").points == 2
        assert standing(result, "B").points == 0

    def test_draw_awards_one_point_each(self):
        result = calculate_standings([match("A", "B", 1, 1)])
        assert standing(result, "A").points == 1
        assert standing(result, "B").points == 1

    def test_loss_awards_zero_points(self):
        result = calculate_standings([match("A", "B", 0, 3)])
        assert standing(result, "A").points == 0

    def test_three_points_not_awarded_for_win(self):
        """Regression: must NOT use the modern 3-point rule."""
        result = calculate_standings([match("A", "B", 1, 0)])
        assert standing(result, "A").points == 2


# ---------------------------------------------------------------------------
# Stat accumulation
# ---------------------------------------------------------------------------

class TestStatAccumulation:
    def test_played_count(self):
        matches = [match("A", "B", 1, 0), match("A", "B", 2, 1)]
        result = calculate_standings(matches)
        assert standing(result, "A").played == 2

    def test_goals_for_and_against(self):
        matches = [match("A", "B", 3, 1), match("C", "A", 2, 0)]
        result = calculate_standings(matches)
        s = standing(result, "A")
        assert s.goals_for == 3      # scored 3 vs B, 0 vs C
        assert s.goals_against == 3  # conceded 1 vs B, 2 vs C

    def test_wins_draws_losses_accumulated(self):
        matches = [
            match("A", "B", 2, 0),  # A wins
            match("A", "B", 1, 1),  # draw
            match("A", "B", 0, 1),  # A loses
        ]
        s = standing(calculate_standings(matches), "A")
        assert s.won == 1
        assert s.drawn == 1
        assert s.lost == 1

    def test_all_teams_appear_in_standings(self):
        matches = [match("A", "B", 1, 0), match("C", "D", 0, 0)]
        teams = {s.team for s in calculate_standings(matches)}
        assert teams == {"A", "B", "C", "D"}


# ---------------------------------------------------------------------------
# Ranking / sort order
# ---------------------------------------------------------------------------

class TestRanking:
    def test_higher_points_ranks_first(self):
        matches = [match("A", "B", 2, 0), match("C", "D", 0, 0)]
        result = calculate_standings(matches)
        assert result[0].team == "A"

    def test_goal_average_breaks_points_tie(self):
        """Team with better GA (GF/GA ratio) should rank higher on equal points."""
        matches = [
            match("A", "C", 3, 1),  # A: 3F 1A → GA 3.000, 2pts
            match("B", "C", 1, 0),  # B: 1F 0A → GA inf,   2pts — actually inf ranks above 3.0
        ]
        # Let's use a cleaner example: same points, different finite GA
        matches = [
            match("A", "X", 4, 1),  # A: 4F, 1A, GA=4.0, 2pts
            match("B", "X", 2, 1),  # B: 2F, 1A, GA=2.0, 2pts
        ]
        result = calculate_standings(matches)
        positions = {s.team: i for i, s in enumerate(result)}
        assert positions["A"] < positions["B"]

    def test_goal_difference_not_used(self):
        """Regression: goal *average* not goal *difference* determines rank."""
        # Team A: 10F 5A  → GD=+5,  GA=2.000
        # Team B: 4F  1A  → GD=+3,  GA=4.000  ← worse GD but better GA
        matches = [
            match("A", "X", 10, 5),
            match("B", "Y", 4, 1),
            # X and Y are padding teams
            match("X", "Y", 0, 0),
        ]
        result = calculate_standings(matches)
        positions = {s.team: i for i, s in enumerate(result)}
        # B has better GA (4.0 > 2.0) so should rank above A despite lower GD
        assert positions["B"] < positions["A"]

    def test_goals_for_breaks_ga_tie(self):
        # Both teams: 2pts, GA=1.0 (equal), but different GF
        matches = [
            match("A", "X", 3, 3),  # A: 3F 3A → GA=1.0, 2pts  ← wait, 3-3 is a draw (1pt)
        ]
        # Rework: A wins 2-2... no. Use wins with equal GA.
        # A: 2F 1A (GA=2.0, 2pts)  B: 4F 2A (GA=2.0, 2pts) → B ranks first on GF
        matches = [
            match("A", "X", 2, 1),
            match("B", "Y", 4, 2),
            match("X", "Y", 0, 0),
        ]
        result = calculate_standings(matches)
        positions = {s.team: i for i, s in enumerate(result)}
        assert positions["B"] < positions["A"]

    def test_alphabetical_final_tiebreaker(self):
        # Two teams, same points, same GA, same GF
        matches = [
            match("Beta", "Alpha", 1, 1),
        ]
        result = calculate_standings(matches)
        assert result[0].team == "Alpha"
        assert result[1].team == "Beta"

    def test_empty_input_returns_empty_list(self):
        assert calculate_standings([]) == []

    def test_single_match_produces_two_teams(self):
        result = calculate_standings([match("A", "B", 1, 0)])
        assert len(result) == 2

    def test_goal_average_infinity_ranks_above_finite(self):
        """A team that has conceded zero goals has infinite GA → top of table."""
        matches = [
            match("A", "X", 5, 0),  # A: 5F 0A → GA=inf
            match("B", "X", 10, 1), # B: 10F 1A → GA=10.0
        ]
        result = calculate_standings(matches)
        assert result[0].team == "A"
