# 01 — Starting state and the three findings (Part 1)

- **Date:** 2026-12-21
- **Performed by:** Yousef (Person 4), working alone on the Skills Practice
- **Starting commit:** `8dd511e` (`develop`, merge of PR #7, v1.1)
- **Branch for this work:** `feature/skills-practice`, created from `develop`
- **Environment:** Windows, PowerShell, Docker Desktop, Python 3.12.10 (host, `py -3.12`), `python:3.12-slim` (container, Python 3.12.16)

## Commands used from a clean state

```text
PS> git switch develop
PS> git pull origin develop
PS> git rev-parse --short HEAD
8dd511e
PS> git switch -c feature/skills-practice

PS> py -3.12 --version
Python 3.12.10
PS> py -3.12 -m unittest discover -s tests
...............................
----------------------------------------------------------------------
Ran 31 tests in 0.866s

OK

PS> docker build -t book-loan-manager .
PS> docker run --rm book-loan-manager python -m unittest discover -s tests
...............................
----------------------------------------------------------------------
Ran 31 tests in 0.136s

OK
```

Screenshot of the local run: `screenshots/2026-12-21_01_local-tests-and-skills-reload.png`.

## Reproducing finding F1 before any change

The skill's helper script (`.agents/skills/book-loan-change-review/scripts/persistence_check.py`) writes a book, a reader, a loan and the report in one container and checks them in a second container that shares the volume.

```text
PS> docker volume create blm_before
blm_before
PS> docker run --name blm_before_a -v blm_before:/app/data -v "${PWD}/.agents/skills/book-loan-change-review/scripts:/checks:ro" book-loan-manager python /checks/persistence_check.py write
WRITE data_dir=/app/data
WRITE book=978-0-13-235088-4 reader=R-001 loan=L-001
WRITE report=/app/reports/loan_report.md
PS> docker rm blm_before_a
blm_before_a
PS> docker run --rm -v blm_before:/app/data -v "${PWD}/.agents/skills/book-loan-change-review/scripts:/checks:ro" book-loan-manager python /checks/persistence_check.py verify
PASS  book persisted
PASS  reader persisted
PASS  loan persisted
FAIL  report persisted at /app/data/reports/loan_report.md
RESULT: FAIL
```

The data survives, the report does not: it was written to `/app/reports`, outside the volume. This is the same failure that was shown by hand in `04-docker/2026-12-12_03_finding-report-not-in-volume.md`, now as a repeatable check.

## The three findings

Full description, evidence and causes: `.agents/skills/book-loan-change-review/references/lessons-learned.md`.

| # | Expected → actual | Evidence | Cause | Preventive rule and check |
|---|---|---|---|---|
| F1 | Report should survive container replacement → written to `/app/reports`, lost | `src/services.py:27` (`DEFAULT_REPORT_PATH = Path("reports") / ...`); `04-docker/…_03`; the run above | **Our input** (spec and plan separated data and report; only a data volume). Demonstrated. | R1: every written file under `resolve_data_dir()`; check = `git grep -n 'Path("' -- src` + two-container check `RESULT: PASS` |
| F2 | Tests run with Python 3.12 → agent reported "27 tests OK" with Python 3.14, no Docker | `03-agent-v1.0/…_04/_05` (screenshots), `06-v1.1/…_03` finding 2 | **Environment** (Windows Store alias, PATH), demonstrated; agent treating any interpreter as success is a hypothesis | R2: print version, use `py -3.12` or Docker, never switch silently; check = version line + `Ran N tests` in the report |
| F3 | Loan already overdue at creation should be rejected → `L-006` (due 2026-12-05) accepted on 2026-12-12 | `04-docker/…_04` (log and observations); `requirements.md:33` only `due_date >= loan_date` | **Our input** (missing rule). Demonstrated. | R3: valid / invalid / boundary examples with `reference_date` before coding; rejected input leaves JSON unchanged; check = one test per example + CLI check |
