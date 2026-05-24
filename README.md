# English First Division League Table — 1974/75

A production-ready command-line application that calculates a football (soccer) league standing table from match results. It is built to compute the English First Division standings after matchday 10 of the 1974/75 season.

---

## Problem

Given a CSV file of match results, produce a league standings table sorted by the rules in force for the English First Division in 1974/75:

- **Win = 2 pts · Draw = 1 pt · Loss = 0 pts**. The 3-point rule was not adopted until 1981/82.
- **Primary tiebreaker: Goal Average**, calculated as Goals For ÷ Goals Against. Goal difference replaced it later, so it is not used here.
- **Secondary tiebreaker: Goals For**, descending.
- **Final deterministic tiebreaker: Team name**, alphabetical ascending.

See [`research/rules_1974_75.md`](research/rules_1974_75.md) for the full rule reference.

---

## Requirements

- Python 3.11+
- No external runtime dependencies. The application uses only the Python standard library.
- Development/test dependencies are listed in `requirements-dev.txt`.

### Setup on macOS / Linux

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
python -m pip install -e .
```

### Setup on Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
python -m pip install -e .
```

> The editable install step, `python -m pip install -e .`, is required because this project uses a `src/` layout. Without installing the package, `python -m league.cli` may fail with `ModuleNotFoundError: No module named 'league'`.

---

## Usage

After running the setup steps, the console command `league` is available.

### File mode

```bash
league --input data/input/results_week1_10.csv --output standings.csv
```

### stdout mode

```bash
league --input data/input/results_week1_10.csv
```

### stdin / stdout mode

```bash
cat data/input/results_week1_10.csv | league > standings.csv
```

On Windows PowerShell:

```powershell
Get-Content data/input/results_week1_10.csv | league > standings.csv
```

### Alternative module execution

This also works after the editable install:

```bash
python -m league.cli --input data/input/results_week1_10.csv --output standings.csv
```

### Generate the 1974/75 matchday 10 table

```bash
league \
  --input data/input/results_week1_10.csv \
  --output data/output/standings_week10.csv
```

To compare the generated file against the expected oracle:

```bash
diff data/output/standings_week10.csv data/output/expected_standings_week10.csv
```

On Windows PowerShell:

```powershell
Compare-Object (Get-Content data/output/standings_week10.csv) (Get-Content data/output/expected_standings_week10.csv)
```

---

## Input Format

CSV file, one completed match per line:

```csv
home_team,away_team,home_goals,away_goals
Everton FC,Derby County,0,0
Liverpool FC,Leicester City,2,1
```

Rules:

- Header row is required.
- Required columns are `home_team`, `away_team`, `home_goals`, and `away_goals`.
- Column order is flexible.
- `home_goals` and `away_goals` must be non-negative integers.
- Team names are case-sensitive and must be consistent across rows.
- Team names are preserved exactly as provided. The parser does not add/remove `FC` suffixes or convert aliases.
- The same team cannot appear as both home and away team in one row.

**Source file:** [`data/input/results_week1_10.csv`](data/input/results_week1_10.csv)

The source file contains 110 match results covering matchdays 1–10 of the 1974/75 English First Division.

---

## Output Format

CSV league table in a conventional format:

```csv
Pos,Team,P,W,D,L,F,A,GA,Pts
1,Everton FC,10,5,5,0,15,10,1.500,15
2,Ipswich Town,10,7,0,3,17,7,2.429,14
```

| Column | Meaning |
|--------|---------|
| Pos    | League position |
| Team   | Club name |
| P      | Matches played |
| W      | Wins |
| D      | Draws |
| L      | Losses |
| F      | Goals for |
| A      | Goals against |
| GA     | Goal average, calculated as F ÷ A and formatted to 3 decimal places |
| Pts    | Points, calculated as 2W + 1D |

**Reference output:** [`data/output/expected_standings_week10.csv`](data/output/expected_standings_week10.csv)

This file is the ground-truth oracle used by the integration tests. Do not modify it unless the research data changes and the reason is documented.

---

## Historical Assumptions

The assignment asks for the English First Division standings in the 10th week of the 1974/75 season.

This solution interprets that as the standings after the first 10 numbered matchdays/rounds from the source schedule, rather than a table frozen on a specific calendar date. This distinction matters because some numbered matchday fixtures were played later in the season.

The input file therefore contains the match results from matchdays 1–10, and the expected output table is calculated from those results only.

---

## Running Tests

```bash
pytest
```

Run with coverage:

```bash
pytest --cov=league tests/
```

Run only the integration test against the real 1974/75 data:

```bash
pytest tests/test_integration.py -v
```

Run only CLI tests:

```bash
pytest tests/test_cli.py -v
```

---

## Project Structure

```text
.
├── README.md                              # Setup, usage, tests, assumptions
├── CLAUDE.md                              # AI assistant project instructions
├── AI_REFLECTION.md                       # Reflection on AI collaboration
├── requirements-dev.txt                   # pytest + coverage, dev only
├── pyproject.toml                         # package metadata and console script
│
├── src/
│   └── league/
│       ├── __init__.py
│       ├── models.py                      # MatchResult / TeamStanding dataclasses
│       ├── parser.py                      # CSV → list[MatchResult]
│       ├── calculator.py                  # standings engine, pure logic
│       ├── formatter.py                   # list[TeamStanding] → CSV output
│       └── cli.py                         # argparse CLI entry point
│
├── data/
│   ├── input/
│   │   └── results_week1_10.csv           # 1974/75 matchdays 1–10 results
│   └── output/
│       └── expected_standings_week10.csv  # reference standings oracle
│
├── tests/
│   ├── fixtures/                          # minimal CSV fixtures for unit tests
│   ├── test_parser.py
│   ├── test_calculator.py
│   ├── test_formatter.py
│   ├── test_cli.py
│   └── test_integration.py
│
├── tools/
│   ├── export_ai_history.py               # copies Claude history into ./ai/
│   └── verify_artifacts.py                # checks mandatory AI artifacts
│
├── research/                              # Phase 0 historical research documents
│   ├── teams_1974_75.md
│   ├── rules_1974_75.md
│   ├── results_week1_10.csv
│   └── expected_standings_week10.md
│
├── .claude/                               # Claude Code session data
└── ai/                                    # exported conversation history
```

---

## The 22 Teams (1974/75)

See [`research/teams_1974_75.md`](research/teams_1974_75.md) for the full list.

Arsenal FC · Birmingham City · Burnley FC · Carlisle United · Chelsea FC · Coventry City · Derby County · Everton FC · Ipswich Town · Leeds United · Leicester City · Liverpool FC · Luton Town · Manchester City · Middlesbrough FC · Newcastle United · Queens Park Rangers · Sheffield United · Stoke City · Tottenham Hotspur · West Ham United · Wolverhampton Wanderers

Note: Manchester United were absent because they were relegated at the end of 1973/74.

---

## AI Collaboration Artifacts

This project was developed with AI assistance. The following artifacts are required by the assessment and should be present before final submission:

| Artifact | Path | Description |
|----------|------|-------------|
| Project instructions | [`CLAUDE.md`](CLAUDE.md) | Context and rules given to the AI assistant |
| Session data | [`.claude/`](.claude/) | Claude Code session files |
| Conversation history | [`ai/`](ai/) | Exported from `~/.claude/projects/...` |
| AI reflection | [`AI_REFLECTION.md`](AI_REFLECTION.md) | Written account of AI collaboration decisions |

Before the final commit, run:

```bash
python tools/verify_artifacts.py
```

If `.claude/` or `ai/` only contain `.gitkeep`, replace those placeholders with the actual Claude session data and exported conversation history before submission.

---

## Research Sources

The following sources were used during Phase 0 research. Full citations are in the linked research files.

- **Teams & standings:** Weltfussball / worldfootball.net — English First Division 1974/75 full schedule and matchday standings → [`research/teams_1974_75.md`](research/teams_1974_75.md)
- **Match results cross-check:** Transfermarkt 1974/75 club schedules, especially Arsenal FC, Carlisle United, Everton FC, Leeds United, Middlesbrough FC, and Tottenham Hotspur
- **Scoring rules and goal-average era:** 11v11 league table notes and Football League historical rule summaries → [`research/rules_1974_75.md`](research/rules_1974_75.md)
- **Liverpool results cross-check:** LFChistory.net 1974/75 match list
- **Expected standings:** computed from the above sources and cross-checked against Weltfussball matchday 10 page → [`research/expected_standings_week10.md`](research/expected_standings_week10.md) and [`data/output/expected_standings_week10.csv`](data/output/expected_standings_week10.csv)

---

## Platform Notes

The project is designed to run on Unix-like systems such as macOS and Linux, and it also works on Windows. The application uses pure Python standard-library code and avoids platform-specific path handling in the CLI and tests.
