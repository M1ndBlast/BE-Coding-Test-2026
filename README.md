# English First Division League Table — 1974/75

A production-ready command-line application that calculates a football (soccer) league standing
table from match results. Built to compute the English First Division standings at the end of
matchday 10 of the 1974/75 season.

---

## Problem

Given a CSV file of match results, produce a league standings table sorted by the rules in force
for the English First Division in 1974/75:

- **Win = 2 pts · Draw = 1 pt · Loss = 0 pts** (the 3-point rule was not adopted until 1981/82)
- **Tiebreaker: Goal Average** (Goals For ÷ Goals Against) — goal difference replaced it in 1976/77
- Secondary tiebreaker: Goals For (descending)
- Final tiebreaker: team name (alphabetical)

See [`research/rules_1974_75.md`](research/rules_1974_75.md) for the full rule reference.

---

## Requirements

- Python 3.11+
- No external runtime dependencies (stdlib only)
- Dev/test dependencies managed via `pip` — do **not** commit installed packages

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
```

---

## Usage

### File mode (recommended)

```bash
python -m league.cli --input data/input/results_week1_10.csv --output standings.csv
```

### stdin / stdout mode

```bash
cat data/input/results_week1_10.csv | python -m league.cli > standings.csv
```

### Run the 1974/75 season example

```bash
python -m league.cli \
  --input  data/input/results_week1_10.csv \
  --output data/output/standings_week10.csv
```

---

## Input Format

CSV file, one match result per line:

```
home_team,away_team,home_goals,away_goals
Everton FC,Derby County,0,0
Liverpool FC,Leicester City,2,1
```

- Header row required
- `home_goals` and `away_goals` must be non-negative integers
- Team names are case-sensitive and must be consistent across rows

**Source file:** [`data/input/results_week1_10.csv`](data/input/results_week1_10.csv)
110 match results covering matchdays 1–10 of the 1974/75 English First Division.

---

## Output Format

CSV league table in the conventional format used in that era:

```
Pos,Team,P,W,D,L,F,A,GA,Pts
1,Everton FC,10,5,5,0,15,10,1.500,15
2,Ipswich Town,10,7,0,3,17,7,2.429,14
...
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
| GA     | Goal average (F ÷ A, 3 decimal places) |
| Pts    | Points (2W + 1D) |

**Reference output:** [`data/output/expected_standings_week10.csv`](data/output/expected_standings_week10.csv)
Ground-truth standings used by integration tests.

---

## Project Structure

```
.
├── README.md                              # This file
├── CLAUDE.md                              # AI assistant project instructions
├── AI_REFLECTION.md                       # Reflection on AI collaboration
├── requirements-dev.txt                   # pytest + coverage (dev only)
│
├── src/
│   └── league/
│       ├── __init__.py
│       ├── models.py                      # MatchResult / TeamStanding dataclasses
│       ├── parser.py                      # CSV → list[MatchResult]
│       ├── calculator.py                  # Standings engine (pure, no I/O)
│       ├── formatter.py                   # list[TeamStanding] → CSV output
│       └── cli.py                         # argparse entry point
│
├── data/
│   ├── input/
│   │   └── results_week1_10.csv           # Match results — 1974/75 matchdays 1–10
│   └── output/
│       └── expected_standings_week10.csv  # Reference standings (ground truth)
│
├── tests/
│   ├── fixtures/                          # Minimal CSV fixtures for unit tests
│   ├── test_parser.py
│   ├── test_calculator.py
│   ├── test_formatter.py
│   └── test_integration.py
│
├── tools/
│   ├── export_ai_history.py               # Copies ~/.claude/projects/… → ./ai/
│   └── verify_artifacts.py               # Checks all mandatory AI files exist
│
├── research/                              # Phase 0 research documents
│   ├── teams_1974_75.md                   # All 22 clubs in the 1974/75 season
│   ├── rules_1974_75.md                   # Scoring & tiebreaker rules
│   ├── results_week1_10.csv               # Raw research source (pre-cleanup)
│   └── expected_standings_week10.md       # Reference standings (markdown)
│
├── .claude/                               # Claude Code session data (committed)
└── ai/                                    # Conversation history exports
```

---

## Running Tests

```bash
pytest                          # all tests
pytest --cov=league tests/      # with coverage report
pytest tests/test_integration.py -v   # integration test only
```

---

## The 22 Teams (1974/75)

See [`research/teams_1974_75.md`](research/teams_1974_75.md) for the full list.

Arsenal FC · Birmingham City · Burnley FC · Carlisle United · Chelsea FC ·
Coventry City · Derby County · Everton FC · Ipswich Town · Leeds United ·
Leicester City · Liverpool FC · Luton Town · Manchester City · Middlesbrough FC ·
Newcastle United · Queens Park Rangers · Sheffield United · Stoke City ·
Tottenham Hotspur · West Ham United · Wolverhampton Wanderers

> Note: Manchester United were **absent** — they were relegated at the end of 1973/74.

---

## AI Collaboration Artifacts

This submission was developed using Claude Code. The following artifacts are included per the
assessment requirements:

| Artifact | Path | Description |
|----------|------|-------------|
| Project instructions | [`CLAUDE.md`](CLAUDE.md) | Context and rules given to the AI assistant |
| Session data | [`.claude/`](.claude/) | Claude Code session files (auto-generated) |
| Conversation history | [`ai/`](ai/) | Exported from `~/.claude/projects/` |
| AI reflection | [`AI_REFLECTION.md`](AI_REFLECTION.md) | Written account of AI collaboration decisions |

---

## Research Sources

The following sources were used during Phase 0 research to establish the historical data.
Full citations are in the linked research files.

- **Teams & standings:** [Weltfussball — English First Division 1974/75](https://www.weltfussball.at/wettbewerb/co91/england-premier-league/se4708/1974-1975/alle-spiele/)
  — full schedule and matchday standings → [`research/teams_1974_75.md`](research/teams_1974_75.md)

- **Match results (cross-check):** [Transfermarkt — 1974/75 club schedules](https://www.transfermarkt.com)
  — used for Arsenal FC, Carlisle United, Everton FC, Leeds United, Middlesbrough FC, Tottenham Hotspur

- **Scoring rules — goal average era:** [11v11 league table notes](https://www.11v11.com/league-tables/league-division-one/21-may-1981/)
  — confirms 2-point system and goal average tiebreaker pre-1976/77 → [`research/rules_1974_75.md`](research/rules_1974_75.md)

- **Liverpool results cross-check:** [LFChistory.net — 1974/75 match list](https://www.lfchistory.net)

- **Expected standings:** computed from the above sources and cross-checked against
  [Weltfussball matchday 10 page](https://www.weltfussball.com/spielplan/eng-premier-league-1974-1975-spieltag/10/)
  → [`research/expected_standings_week10.md`](research/expected_standings_week10.md)
  → [`data/output/expected_standings_week10.csv`](data/output/expected_standings_week10.csv)

---

## Platform Notes

Designed to run on Unix-like systems (macOS / Linux). Pure Python stdlib — no compiled
extensions. Windows-compatible paths are avoided in the CLI and tests.
