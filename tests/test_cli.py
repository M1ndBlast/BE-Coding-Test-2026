"""Tests for league.cli."""
from __future__ import annotations

import csv
import io
import sys
from pathlib import Path

import pytest

from league.cli import build_parser, main

FIXTURES = Path(__file__).parent / "fixtures"
SAMPLE_INPUT = FIXTURES / "sample_input.csv"
SAMPLE_OUTPUT = FIXTURES / "sample_output.csv"


class TestCliBuildParser:
    def test_no_args_is_valid(self):
        args = build_parser().parse_args([])
        assert args.input is None
        assert args.output is None

    def test_input_and_output_accepted(self):
        args = build_parser().parse_args(["--input", "a.csv", "--output", "b.csv"])
        assert args.input == "a.csv"
        assert args.output == "b.csv"

    def test_help_exits_zero(self):
        with pytest.raises(SystemExit) as exc_info:
            build_parser().parse_args(["--help"])
        assert exc_info.value.code == 0


class TestCliMain:
    def test_file_mode_produces_correct_output(self, tmp_path):
        out_file = tmp_path / "out.csv"
        exit_code = main(["--input", str(SAMPLE_INPUT), "--output", str(out_file)])
        assert exit_code == 0
        actual = list(csv.DictReader(out_file.open(newline="")))
        expected = list(csv.DictReader(SAMPLE_OUTPUT.open(newline="")))
        assert len(actual) == len(expected)
        for a, e in zip(actual, expected):
            assert a["Team"] == e["Team"]
            assert a["Pts"] == e["Pts"]

    def test_output_file_is_created(self, tmp_path):
        out_file = tmp_path / "standings.csv"
        main(["--input", str(SAMPLE_INPUT), "--output", str(out_file)])
        assert out_file.exists()
        assert out_file.stat().st_size > 0

    def test_stdout_mode_writes_csv_to_stdout(self, monkeypatch, capsys):
        monkeypatch.setattr(sys, "stdin", SAMPLE_INPUT.open(newline="", encoding="utf-8"))
        exit_code = main([])
        assert exit_code == 0
        captured = capsys.readouterr().out
        rows = list(csv.DictReader(io.StringIO(captured)))
        assert len(rows) == 4  # sample fixture has 4 teams
        assert rows[0]["Team"] == "Team A"

    def test_missing_input_file_returns_exit_1(self, capsys):
        exit_code = main(["--input", "nonexistent_file.csv"])
        assert exit_code == 1
        assert "Error" in capsys.readouterr().err

    def test_invalid_csv_returns_exit_1(self, tmp_path, capsys):
        bad = tmp_path / "bad.csv"
        bad.write_text("wrong,headers\nfoo,bar\n", encoding="utf-8")
        exit_code = main(["--input", str(bad)])
        assert exit_code == 1
        assert "Error" in capsys.readouterr().err
