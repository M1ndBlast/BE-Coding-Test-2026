"""Tests for league.formatter."""
from __future__ import annotations

import csv
import io

import pytest

from league.formatter import write_csv, format_goal_average, HEADERS
from league.models import TeamStanding


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_standing(
    team: str = "Team A",
    played: int = 3,
    won: int = 2,
    drawn: int = 1,
    lost: int = 0,
    goals_for: int = 5,
    goals_against: int = 2,
) -> TeamStanding:
    return TeamStanding(
        team=team,
        played=played,
        won=won,
        drawn=drawn,
        lost=lost,
        goals_for=goals_for,
        goals_against=goals_against,
    )


def parse_output(text: str) -> list[dict]:
    return list(csv.DictReader(io.StringIO(text)))


# ---------------------------------------------------------------------------
# write_csv
# ---------------------------------------------------------------------------

class TestWriteCsv:
    def test_output_has_correct_headers(self):
        buf = io.StringIO()
        write_csv([make_standing()], buf)
        rows = parse_output(buf.getvalue())
        assert list(rows[0].keys()) == HEADERS

    def test_position_column_starts_at_one(self):
        standings = [make_standing("A"), make_standing("B")]
        buf = io.StringIO()
        write_csv(standings, buf)
        rows = parse_output(buf.getvalue())
        assert rows[0]["Pos"] == "1"
        assert rows[1]["Pos"] == "2"

    def test_position_is_sequential(self):
        standings = [make_standing(f"Team {c}") for c in "ABCDE"]
        buf = io.StringIO()
        write_csv(standings, buf)
        rows = parse_output(buf.getvalue())
        for i, row in enumerate(rows, start=1):
            assert row["Pos"] == str(i)

    def test_team_name_preserved(self):
        buf = io.StringIO()
        write_csv([make_standing("Liverpool FC")], buf)
        rows = parse_output(buf.getvalue())
        assert rows[0]["Team"] == "Liverpool FC"

    def test_points_calculated_correctly(self):
        # 2W + 1D = 5 pts
        s = make_standing(won=2, drawn=1, lost=0)
        buf = io.StringIO()
        write_csv([s], buf)
        rows = parse_output(buf.getvalue())
        assert rows[0]["Pts"] == "5"

    def test_goal_average_formatted_to_three_decimal_places(self):
        s = make_standing(goals_for=15, goals_against=7)  # 15/7 = 2.142857...
        buf = io.StringIO()
        write_csv([s], buf)
        rows = parse_output(buf.getvalue())
        assert rows[0]["GA"] == "2.143"

    def test_empty_standings_writes_header_only(self):
        buf = io.StringIO()
        write_csv([], buf)
        lines = [l for l in buf.getvalue().splitlines() if l]
        assert len(lines) == 1  # header only

    def test_all_stat_columns_present(self):
        s = make_standing(played=10, won=6, drawn=2, lost=2, goals_for=20, goals_against=8)
        buf = io.StringIO()
        write_csv([s], buf)
        row = parse_output(buf.getvalue())[0]
        assert row["P"]  == "10"
        assert row["W"]  == "6"
        assert row["D"]  == "2"
        assert row["L"]  == "2"
        assert row["F"]  == "20"
        assert row["A"]  == "8"


# ---------------------------------------------------------------------------
# format_goal_average
# ---------------------------------------------------------------------------

class TestFormatGoalAverage:
    def test_finite_value_three_decimal_places(self):
        assert format_goal_average(2.142857) == "2.143"

    def test_whole_number_shows_three_decimal_places(self):
        assert format_goal_average(2.0) == "2.000"

    def test_zero(self):
        assert format_goal_average(0.0) == "0.000"

    def test_infinity_returns_inf_string(self):
        assert format_goal_average(float("inf")) == "inf"

    def test_rounding_up(self):
        assert format_goal_average(1.9999) == "2.000"

    def test_rounding_down(self):
        assert format_goal_average(1.3333) == "1.333"
