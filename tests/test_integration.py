"""Integration tests — end-to-end pipeline against real 1974/75 data."""
from __future__ import annotations

import csv
import io
from pathlib import Path

import pytest

from league.parser import parse_file
from league.calculator import calculate_standings
from league.formatter import write_csv

DATA_DIR = Path(__file__).parent.parent / "data"
INPUT_CSV = DATA_DIR / "input" / "results_week1_10.csv"
EXPECTED_CSV = DATA_DIR / "output" / "expected_standings_week10.csv"


def read_csv_rows(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class TestEndToEnd:
    def test_input_file_exists(self):
        assert INPUT_CSV.exists(), f"Input file missing: {INPUT_CSV}"

    def test_expected_output_file_exists(self):
        assert EXPECTED_CSV.exists(), f"Expected output missing: {EXPECTED_CSV}"

    def test_standings_match_expected_output(self):
        """Full pipeline: parse → calculate → format → compare to oracle."""
        matches = parse_file(str(INPUT_CSV))
        standings = calculate_standings(matches)

        buf = io.StringIO()
        write_csv(standings, buf)
        buf.seek(0)

        actual_rows = list(csv.DictReader(buf))
        expected_rows = read_csv_rows(EXPECTED_CSV)

        assert len(actual_rows) == len(expected_rows), (
            f"Row count mismatch: got {len(actual_rows)}, expected {len(expected_rows)}"
        )

        for i, (actual, expected) in enumerate(zip(actual_rows, expected_rows), start=1):
            assert actual["Pos"]  == expected["Pos"],  f"Pos mismatch at row {i}: {actual['Team']}"
            assert actual["Team"] == expected["Team"], f"Team mismatch at row {i}: got {actual['Team']!r}, expected {expected['Team']!r}"
            assert actual["P"]    == expected["P"],    f"P mismatch for {actual['Team']}"
            assert actual["W"]    == expected["W"],    f"W mismatch for {actual['Team']}"
            assert actual["D"]    == expected["D"],    f"D mismatch for {actual['Team']}"
            assert actual["L"]    == expected["L"],    f"L mismatch for {actual['Team']}"
            assert actual["F"]    == expected["F"],    f"F mismatch for {actual['Team']}"
            assert actual["A"]    == expected["A"],    f"A mismatch for {actual['Team']}"
            assert actual["Pts"]  == expected["Pts"],  f"Pts mismatch for {actual['Team']}"
            # GA compared as float to tolerate minor rounding differences
            assert abs(float(actual["GA"]) - float(expected["GA"])) < 0.001, (
                f"GA mismatch for {actual['Team']}: got {actual['GA']}, expected {expected['GA']}"
            )

    def test_all_22_teams_present(self):
        matches = parse_file(str(INPUT_CSV))
        standings = calculate_standings(matches)
        assert len(standings) == 22, f"Expected 22 teams, got {len(standings)}"

    def test_top_team_is_everton(self):
        """Everton led the table after matchday 10 of 1974/75."""
        matches = parse_file(str(INPUT_CSV))
        standings = calculate_standings(matches)
        assert standings[0].team == "Everton FC"

    def test_bottom_team_is_queens_park_rangers(self):
        matches = parse_file(str(INPUT_CSV))
        standings = calculate_standings(matches)
        assert standings[-1].team == "Queens Park Rangers"

    def test_everton_unbeaten_after_10_matches(self):
        matches = parse_file(str(INPUT_CSV))
        standings = calculate_standings(matches)
        everton = next(s for s in standings if s.team == "Everton FC")
        assert everton.lost == 0
        assert everton.played == 10
