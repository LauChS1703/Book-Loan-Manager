# 03 — Independent verification of v1.1 (REQ-06)

- **Date:** 2026-12-13
- **Performed by:** Person 3 (with an AI assistant used only for reviewing)
- **Code verified:** commit `95236e0` exported with `git archive` to a clean folder
- **Interpreter:** CPython 3.12.16

## 1. Scope of the change — CONFIRMED

`git diff --stat develop 95236e0`: 7 files (`README.md`, `src/cli.py`, `src/models.py`, `src/services.py`, 3 test modules), 249 insertions, 27 deletions. `repositories.py`, `main.py`, `requirements.md`, `implementation-plan.md`, `TEAM_GUIDE.md` and `evidence/` untouched. 4 commits only on `feature/due-soon-alerts`, not pushed.

## 2. Test suite with Python 3.12 — CONFIRMED

```text
Ran 31 tests in 0.586s
OK
```

## 3. Own boundary checks (reference date 2026-12-10)

| Loan | Due date | Expected | Result |
|---|---|---|---|
| L-001 | 2026-12-10 (0 days) | Due Soon | Due Soon ✔ |
| L-002 | 2026-12-13 (3 days) | Due Soon | Due Soon ✔ |
| L-003 | 2026-12-14 (4 days) | Active | Active ✔ |
| L-004 | 2026-12-09 (overdue) | Overdue | Overdue ✔ |
| L-005 | 2026-12-11, returned | Returned | Returned ✔ |

- `list_due_soon_loans("2026-12-10")` → `['L-001', 'L-002']` ✔ (sorted by due date)
- Reader summary R-001 → 3 active / 0 overdue ✔; R-002 → 1 active / 1 overdue ✔
- A reader with only due-soon loans can still borrow (L-006 created) ✔
- Markdown report shows Due Soon / Active / Overdue / Returned in the Status column, v1.0 structure unchanged ✔
- `python -m src.main` shows the `(v1.1)` banner and option `11. Due-soon loan alerts`; no startup alert ✔

## 4. Findings for the report

1. **Requirement change vs. existing tests:** four v1.0 tests had to change (2 because the status semantics changed, 2 because the CLI menu/input sequence changed). The agent detected the two semantic conflicts in the review step before coding and listed every modified test in its summary. Expected for an incremental requirement, but it shows that tests encode the version they were written for.
2. **Same environment issue as v1.0:** the agent again used Python 3.14.7 instead of 3.12 (Windows Store alias). Re-verified with 3.12.16.
3. **Comparison v1.0 vs v1.1:** v1.0 needed 2 prompts and 7 commits (1,644 lines); v1.1 needed 2 prompts and 4 commits (249 insertions). The review-first prompt again prevented ambiguous implementation choices (startup alert and reader summary scope were decided by the team, not by the agent).
4. Docker run of the v1.1 tests: 31 tests OK inside the container — see `2026-12-13_04_docker-tests-and-quota.md`.
