# 03 — Improvement with the skill: keep the report in the persistent data directory (Part 3)

- **Fixes:** F1 (report lost when the container is replaced)
- **Branch:** `feature/skills-practice`; base `e8ac461` (skill commit) on top of `8dd511e`
- **Agent commits:** `0397611` fix, `dad7292` tests, `93f4c1b` docs (no push, no merge)
- **Full transcript:** `agent-logs/part3_with_skill_review_and_implementation.txt`

## Expected behaviour, defined before asking the agent

Option 10 writes the report to `<BOOK_LOAN_DATA_DIR>/reports/loan_report.md` (Docker: `/app/data/reports/loan_report.md`). An explicit `output_path` still wins. The report content does not change.

| # | Type | Example | Expected |
|---|---|---|---|
| E1 | Valid | Docker volume, export, `docker rm`, new container | report still present; persistence check `RESULT: PASS` |
| E2 | Boundary | no `BOOK_LOAN_DATA_DIR` | `data/reports/loan_report.md` |
| E3 | Boundary | `output_path` given | exactly that file |

## Agent workflow

1. **Review (mode `plan`).** The agent read the skill, mapped the change to REQ-05, §6, AC-05, AC-06, ran the R1 grep, and asked 6 questions: constructor parameter vs. `resolve_data_dir()`, removing `/app/reports` from the Dockerfile, removing `DEFAULT_REPORT_PATH`, docs and `.gitignore` scope, branch, migration. It also found that an existing CLI test asserted the old path.
2. **Human decisions (1 intervention):** optional `data_dir` in `LibraryService` passed from `main.py`; remove `/app/reports`; remove the constant; update `.gitignore`, README §5/§9, `requirements.md` REQ-05/AC-05; stay on `feature/skills-practice`; no migration.
3. **Implementation (mode `accept-edits`).** 8 files, 3 commits, then all verification steps of the skill. Every command (tests, Docker, git commit) needed approval; none was rejected.

## Diff review (human)

```text
git diff 8dd511e..HEAD --stat  (code part)
 Dockerfile             |  2 +-
 src/main.py            |  2 +-
 src/services.py        | 12 ++-
 tests/test_cli.py      | 50 ++++++---
 tests/test_services.py | 72 ++++++++++++-
```

- `src/services.py`: `DEFAULT_REPORT_PATH` removed; `LibraryService(..., data_dir=None)`; default target `resolve_data_dir(self._data_dir) / "reports" / "loan_report.md"`; `output_path` unchanged.
- `src/main.py`: passes `data_dir=resolved_dir`.
- `Dockerfile`: `RUN mkdir -p /app/data` (no `/app/reports`).
- No change to report content, CLI, repositories or models.
- Design note: the service now knows the data directory (before, only repositories did). This is a small SRP compromise, chosen as the smallest change because the report was already written by the service.

## Independent verification (run by Person 4, not by the agent)

```text
PS> py -3.12 -m unittest discover -s tests
Ran 36 tests in 1.653s
OK

PS> docker build -t book-loan-manager .        (… [5/5] RUN mkdir -p /app/data …)
PS> docker run --rm book-loan-manager python -m unittest discover -s tests
Ran 36 tests in 0.144s
OK

PS> docker volume create blm_indep
PS> docker run --name blm_indep_a -v blm_indep:/app/data -v "${PWD}/.agents/skills/book-loan-change-review/scripts:/checks:ro" book-loan-manager python /checks/persistence_check.py write
WRITE data_dir=/app/data
WRITE book=978-0-13-235088-4 reader=R-001 loan=L-001
WRITE report=/app/data/reports/loan_report.md
PS> docker rm blm_indep_a
PS> docker run --rm -v blm_indep:/app/data -v "${PWD}/.agents/skills/book-loan-change-review/scripts:/checks:ro" book-loan-manager python /checks/persistence_check.py verify
PASS  book persisted
PASS  reader persisted
PASS  loan persisted
PASS  report persisted at /app/data/reports/loan_report.md
RESULT: PASS
```

Manual regression checks in the CLI (same volume, new container `docker run -it --rm -v blm_indep:/app/data book-loan-manager`):

```text
Select an option: 8 → L-001 → 2026-12-10   Loan returned: L-001 on 2026-12-10
Select an option: 8 → L-001 → 2026-12-11   Error: Loan 'L-001' has already been returned.
Select an option: 7 → 978-0-13-235088-4 → R-999 → 2026-12-01 → 2026-12-15 → (blank)
                                           Error: Unknown reader_id: 'R-999'.
Select an option: 10 → 2026-12-12          Report exported to /app/data/reports/loan_report.md
```

## Result

| Check | Before (`8dd511e`) | After (`93f4c1b`) |
|---|---|---|
| Tests, Python 3.12 (host) | 31 OK | 36 OK |
| Tests in Docker | 31 OK | 36 OK |
| Persistence check (E1) | `RESULT: FAIL` (report) | `RESULT: PASS` |
| E2, E3 | — | covered by new unit tests (reported by agent; part of the 36 tests run independently) |
| Regression AC-02 (double return), AC-03 (unknown reader) | — | PASS (manual, Docker) |

## Manual interventions and things the agent did not do as asked

- 1 intervention: answering the 6 review questions. All command approvals were accepted.
- One agent command failed during the review ("1 command: 1 failed"); the agent continued with other commands.
- For AC-01 in its own CLI check the agent used due date `2026-12-10` instead of `2026-12-15` from `requirements.md`. Harmless for this change, but it did not reuse the exact acceptance example.
- The agent did not re-run AC-02 to AC-04 by hand in Docker and said so in its report; they were checked independently above (AC-02, AC-03).
- The skill says "branch from develop"; the agent noticed the conflict with the existing branch and asked instead of deciding.
