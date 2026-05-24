# CLAUDE.md — Project Instructions for AI Assistants

## What this project is

A production-ready Python CLI tool that calculates football (soccer) league standings from CSV match results.

The primary use case is reproducing the English First Division table after matchday 10 of the 1974/75 season.

## Language & runtime

- Python 3.11+
- Runtime dependencies: Python standard library only (`csv`, `argparse`, `dataclasses`, `sys`, `math`, `pathlib`, etc.)
- Development dependencies: `pytest`, `pytest-cov`, listed in `requirements-dev.txt`
- Do **not** add runtime pip dependencies

## Setup commands

This project uses a `src/` layout, so the package must be installed before running the CLI manually.

### macOS / Linux

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
python -m pip install -e .
```

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
python -m pip install -e .
```

## CLI entry point

Preferred command after editable install:

```bash
league --input data/input/results_week1_10.csv --output standings.csv
```

stdout mode:

```bash
league --input data/input/results_week1_10.csv
```

stdin/stdout mode:

```bash
cat data/input/results_week1_10.csv | league > standings.csv
```

Alternative module execution, also after editable install:

```bash
python -m league.cli --input data/input/results_week1_10.csv --output standings.csv
```

Do not document `python -m league.cli` as working before `python -m pip install -e .`; with a `src/` layout it can fail with `ModuleNotFoundError`.

## Key domain rules

| Rule | Value | Note |
|------|-------|------|
| Win | 2 pts | The 3-point rule was not introduced until 1981/82 |
| Draw | 1 pt | |
| Loss | 0 pts | |
| Tiebreaker 1 | Goal Average = GF ÷ GA, descending | Goal difference was not used for this season |
| Tiebreaker 2 | Goals For, descending | |
| Tiebreaker 3 | Team name, ascending | Deterministic final ordering |
| GA edge case | `float('inf')` if goals_against == 0 and goals_for > 0 | Avoids division by zero and ranks above finite averages |

## Historical assumption

The assignment asks for the standings in the 10th week of the 1974/75 English First Division.

This project interprets that as the table after the first 10 numbered matchdays/rounds listed by the source schedule, not as a table frozen on a specific calendar date. This matters because some numbered matchday fixtures were played later in the season.

The dataset in `data/input/results_week1_10.csv` contains matchdays 1–10 only. The reference output in `data/output/expected_standings_week10.csv` is the integration-test oracle.

## Team names

- Team names are case-sensitive.
- Preserve team names exactly as they appear in the CSV.
- Do not normalize names.
- Do not translate names.
- Do not add or remove `FC` suffixes.
- Do not use aliases such as `QPR`, `Man City`, or `Spurs`.
- The parser may use `strip()` only to validate that a field is not blank, but the stored team name must not be altered.

## Project layout

```text
src/league/      production source: models, parser, calculator, formatter, cli
tests/           pytest test suite
tests/fixtures/  minimal CSV fixtures for unit and CLI tests
data/input/      real match data CSVs, committed
data/output/     expected output CSVs, committed and used as test oracle
tools/           AI artifact utility scripts
research/        Phase 0 historical research documents, read-only reference
.claude/         Claude Code session data, commit actual session files before final submission
ai/              Conversation history exports, populate before final submission
```

## Running tests

```bash
pytest
pytest --cov=league tests/
pytest tests/test_integration.py -v
pytest tests/test_cli.py -v
```

## Expected test coverage themes

Tests should cover:

- CSV parsing and validation
- Missing required columns
- Non-integer and negative goals
- Blank team names
- Same home and away team rejection
- 2-point win rule
- 1-point draw rule
- Goal average over goal difference
- Goals-for tiebreaker
- Deterministic alphabetical final tiebreaker
- CSV output formatting
- CLI file mode
- CLI stdin/stdout mode
- Integration against `data/output/expected_standings_week10.csv`

## Mandatory AI artifacts

| File/Folder | Required action |
|-------------|-----------------|
| `CLAUDE.md` | Keep this file updated as project instructions evolve |
| `.claude/` | Commit Claude Code session data, not only a placeholder |
| `ai/` | Populate with conversation history exported from `~/.claude/projects/...` |
| `AI_REFLECTION.md` | Write manually before final submission |
| `README.md` | Keep setup, run, test, and assumptions accurate |

Before final commit:

```bash
python tools/verify_artifacts.py
```

## Commit message convention

Every commit should follow this structure:

```text
<type>(<scope>): <subject>
```

Examples:

```text
research(data): add 1974/75 First Division teams and rules
chore(config): scaffold project structure and packaging
feat(calculator): implement standings engine with goal-average ranking
test(parser): add CSV validation edge cases
feat(cli): add file and stream modes
docs(readme): document editable install for src layout
```

## Do not

- Add runtime pip dependencies
- Commit `.venv/`, `__pycache__/`, `.pytest_cache/`, `.coverage`, `dist/`, `build/`, or `*.egg-info/`
- Commit the coding-test PDF unless explicitly required
- Modify `data/output/expected_standings_week10.csv` without documenting why
- Normalize or alter team names
- Use goal difference instead of goal average
- Use the 3-point system
