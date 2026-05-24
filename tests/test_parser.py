"""Tests for league.parser."""
from __future__ import annotations

import io
import pytest

from league.parser import parse_csv, parse_file
from league.models import MatchResult


# ---------------------------------------------------------------------------
# parse_csv
# ---------------------------------------------------------------------------

class TestParseCsvValid:
    def test_returns_list_of_match_results(self):
        csv = "home_team,away_team,home_goals,away_goals\nTeam A,Team B,2,1\n"
        results = parse_csv(io.StringIO(csv))
        assert len(results) == 1
        assert isinstance(results[0], MatchResult)

    def test_single_row_fields_are_mapped_correctly(self):
        csv = "home_team,away_team,home_goals,away_goals\nTeam A,Team B,3,0\n"
        r = parse_csv(io.StringIO(csv))[0]
        assert r.home_team == "Team A"
        assert r.away_team == "Team B"
        assert r.home_goals == 3
        assert r.away_goals == 0

    def test_multiple_rows(self):
        csv = (
            "home_team,away_team,home_goals,away_goals\n"
            "Team A,Team B,2,1\n"
            "Team C,Team D,0,0\n"
        )
        results = parse_csv(io.StringIO(csv))
        assert len(results) == 2

    def test_empty_file_returns_empty_list(self):
        csv = "home_team,away_team,home_goals,away_goals\n"
        assert parse_csv(io.StringIO(csv)) == []

    def test_column_order_independence(self):
        csv = "away_team,home_goals,home_team,away_goals\nTeam B,2,Team A,1\n"
        r = parse_csv(io.StringIO(csv))[0]
        assert r.home_team == "Team A"
        assert r.away_goals == 1

    def test_zero_zero_draw(self):
        csv = "home_team,away_team,home_goals,away_goals\nTeam A,Team B,0,0\n"
        r = parse_csv(io.StringIO(csv))[0]
        assert r.home_goals == 0
        assert r.away_goals == 0

    def test_team_names_with_spaces_preserved(self):
        csv = "home_team,away_team,home_goals,away_goals\nManchester City,Queens Park Rangers,2,0\n"
        r = parse_csv(io.StringIO(csv))[0]
        assert r.home_team == "Manchester City"
        assert r.away_team == "Queens Park Rangers"


class TestParseCsvInvalid:
    def test_missing_column_raises_value_error(self):
        csv = "home_team,away_team,home_goals\nTeam A,Team B,2\n"
        with pytest.raises(ValueError, match="away_goals"):
            parse_csv(io.StringIO(csv))

    def test_non_integer_goals_raises_value_error(self):
        csv = "home_team,away_team,home_goals,away_goals\nTeam A,Team B,two,1\n"
        with pytest.raises(ValueError):
            parse_csv(io.StringIO(csv))

    def test_negative_goals_raises_value_error(self):
        csv = "home_team,away_team,home_goals,away_goals\nTeam A,Team B,-1,0\n"
        with pytest.raises(ValueError):
            parse_csv(io.StringIO(csv))

    def test_blank_team_name_raises_value_error(self):
        csv = "home_team,away_team,home_goals,away_goals\n,Team B,1,0\n"
        with pytest.raises(ValueError):
            parse_csv(io.StringIO(csv))

    def test_same_home_and_away_team_raises_value_error(self):
        csv = "home_team,away_team,home_goals,away_goals\nTeam A,Team A,1,0\n"
        with pytest.raises(ValueError, match="same team"):
            parse_csv(io.StringIO(csv))

    def test_csv_with_no_header_raises_value_error(self):
        """A file with no header must fail with a clear message, not silently."""
        csv = "Team A,Team B,2,1\n"
        with pytest.raises(ValueError, match="Missing required column"):
            parse_csv(io.StringIO(csv))

    def test_empty_home_team_field_raises_value_error(self):
        csv = "home_team,away_team,home_goals,away_goals\n\"\",Team B,1,0\n"
        with pytest.raises(ValueError, match="[Bb]lank team"):
            parse_csv(io.StringIO(csv))

    def test_empty_away_team_field_raises_value_error(self):
        csv = "home_team,away_team,home_goals,away_goals\nTeam A,\"\",1,0\n"
        with pytest.raises(ValueError, match="[Bb]lank team"):
            parse_csv(io.StringIO(csv))

    def test_float_goals_raises_value_error(self):
        csv = "home_team,away_team,home_goals,away_goals\nTeam A,Team B,1.5,0\n"
        with pytest.raises(ValueError):
            parse_csv(io.StringIO(csv))


# ---------------------------------------------------------------------------
# parse_file
# ---------------------------------------------------------------------------

class TestParseFile:
    def test_reads_fixture_file(self):
        from pathlib import Path
        fixture = Path(__file__).parent / "fixtures" / "sample_input.csv"
        results = parse_file(str(fixture))
        assert len(results) == 6

    def test_missing_file_raises_file_not_found(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            parse_file(str(tmp_path / "nonexistent.csv"))


class TestIntegrationPlayed:
    def test_all_teams_have_ten_matches_played(self):
        """Every team in the 1974/75 dataset must have played exactly 10 matches."""
        from pathlib import Path
        from league.calculator import calculate_standings
        fixture = Path(__file__).parent.parent / "data" / "input" / "results_week1_10.csv"
        matches = parse_file(str(fixture))
        standings = calculate_standings(matches)
        for s in standings:
            assert s.played == 10, f"{s.team} has played={s.played}, expected 10"
