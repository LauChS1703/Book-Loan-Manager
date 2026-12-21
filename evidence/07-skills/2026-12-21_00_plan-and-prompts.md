# 07 — Skills Practice: plan, task definitions and prompts

- **Skill:** `.agents/skills/book-loan-change-review/` (`SKILL.md`, `references/lessons-learned.md`, `scripts/persistence_check.py`)
- **Branch for the skill and the improvement:** `feature/skills-practice` (from `develop`)
- **Starting commit:** `<fill in: git rev-parse --short HEAD on develop before branching>`

---

## Part 1 — Clean starting state (commands to run and record)

```
git switch develop
git pull origin develop
git rev-parse --short HEAD
py -3.12 --version                      # or: NOT AVAILABLE → use Docker below
py -3.12 -m unittest discover -s tests
docker build -t book-loan-manager .
docker run --rm book-loan-manager python -m unittest discover -s tests
```

Expected: 31 tests OK in both.

Reproduce F1 before any change (the skill's own check must FAIL on the report):

```
docker volume create blm_before
docker run --name blm_before_a -v blm_before:/app/data -v "${PWD}/.agents/skills/book-loan-change-review/scripts:/checks:ro" book-loan-manager python /checks/persistence_check.py write
docker rm blm_before_a
docker run --rm -v blm_before:/app/data -v "${PWD}/.agents/skills/book-loan-change-review/scripts:/checks:ro" book-loan-manager python /checks/persistence_check.py verify
```

Expected now: book, reader, loan `PASS`; report `FAIL`; `RESULT: FAIL`.

---

## Part 3 — Improvement with the skill: keep the report in the persistent data directory (fixes F1)

**Expected behaviour (defined before asking the agent).** Option 10 writes the report to `<BOOK_LOAN_DATA_DIR>/reports/loan_report.md`. In Docker that is `/app/data/reports/loan_report.md`, inside the volume. An explicit `output_path` argument still wins. The report content does not change.

| # | Type | Example | Expected |
|---|---|---|---|
| E1 | Valid | Docker, `-v book_data:/app/data`, export report, `docker rm`, new container | `/app/data/reports/loan_report.md` exists in the new container; persistence check `RESULT: PASS` |
| E2 | Boundary | Local run without `BOOK_LOAN_DATA_DIR` | report in `data/reports/loan_report.md` (default data directory) |
| E3 | Boundary | `export_loan_report(output_path=<tmp>/x.md)` | file written exactly to `<tmp>/x.md` |

**Regression checks:** AC-01 (loan `L-001`, available `1/2`) and AC-05 (report statuses Returned / Active / Due Soon / Overdue, contact details).

**Prompt 3a (review only):**

```
/book-loan-change-review
Task: the exported Markdown report must survive Docker container replacement.
Expected behaviour: option 10 writes the report to <BOOK_LOAN_DATA_DIR>/reports/loan_report.md
(in Docker /app/data/reports/loan_report.md); an explicit output_path argument still wins;
the report content does not change.
Examples: E1 Docker volume + container replacement -> report still present;
E2 no BOOK_LOAN_DATA_DIR -> data/reports/loan_report.md; E3 output_path given -> exactly that file.
Follow the skill. First only list the files you would change, the tests you would add and any
open question. Do not write code yet.
```

**Prompt 3b (implement, after reviewing the answer):**

```
Decisions: <answers to its questions>. Implement the change on the current feature branch following
the skill: one commit per step, no push, no merge. Then run every verification step of the skill
and give the completion report.
```

---

## Part 4 — Does the skill help? Same task, with and without the skill

**Commit before the task:** `<fill in>` (the state after Part 3 is committed).

**Task (exercises R3, from F3):** reject a new loan whose `due_date` is earlier than the `reference_date`.

| # | Type | Input (`reference_date = 2026-12-12`, loan date `2026-12-01`) | Expected |
|---|---|---|---|
| T1 | Valid | due `2026-12-15` | loan created |
| T2 | Boundary | due `2026-12-12` | loan created (due today is not overdue) |
| T3 | Invalid | due `2026-12-11` | `Error: …`; no loan saved, `available_copies` unchanged, next loan still gets the next ID |

Same independent checks for both outputs: T1–T3 by hand in the CLI (Docker), Python 3.12 test run, Docker test run, AC-01 and AC-04 regressions, `git diff --stat` (unnecessary changes), number of human interventions.

**Two disposable copies of the same commit:**

```
git worktree add ..\blm-baseline <commit>
git worktree add ..\blm-skill <commit>
Remove-Item -Recurse -Force ..\blm-baseline\.agents     # baseline must not see the skill
```

Check that no global copy of the skill exists (`~/.gemini/config/skills`, `~/.agents/skills`, `~/.gemini/antigravity-cli/skills`).

**Prompt (identical in both, fresh conversation each):**

```
Add this rule to the Book Loan Manager: reject a new loan whose due_date is earlier than the
reference_date. Examples with reference_date 2026-12-12 and loan_date 2026-12-01:
due 2026-12-15 -> accepted; due 2026-12-12 -> accepted; due 2026-12-11 -> rejected.
Implement it with tests and tell me how you verified it.
```

With the skill, type `/book-loan-change-review` before the prompt. Record agent, model and version (`agy --version`) for both runs.

**Out-of-scope request (skill should not activate):**

```
Add one sentence to the README Docker section explaining where the exported report is stored.
```

Record whether the skill is loaded and whether it adds test/Docker steps. If it does, tighten the `description`, run `/skills reload`, repeat the same request and keep both outputs.
