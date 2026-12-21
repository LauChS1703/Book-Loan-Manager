# 04 — Does the skill help? Baseline vs. with skill (Part 4)

## Setup

- **Commit before the task:** `93f4c1b` (after Part 3)
- **Two disposable copies of the same commit:**
  ```text
  git worktree add ..\blm-baseline 93f4c1b
  git worktree add ..\blm-skill 93f4c1b
  Remove-Item -Recurse -Force ..\blm-baseline\.agents
  ```
- **Agent / model / version (both runs):** Antigravity CLI 1.5.25, Gemini Helium (High), same account, mode `accept-edits`, fresh conversation each.
- **Task (exercises R3, from F3):** reject a new loan whose `due_date` is earlier than the `reference_date`.
- **Identical prompt** (with the skill: `/book-loan-change-review` in front):
  ```text
  Add this rule to the Book Loan Manager: reject a new loan whose due_date is earlier than the
  reference_date. Examples with reference_date 2026-12-12 and loan_date 2026-12-01:
  due 2026-12-15 -> accepted; due 2026-12-12 -> accepted; due 2026-12-11 -> rejected.
  Implement it with tests and tell me how you verified it.
  ```
- **Outputs kept separate:** `2026-12-21_04a_baseline-without-skill.diff`, `2026-12-21_04b_with-skill.diff`, `agent-logs/part4a_baseline_without_skill.txt`, `agent-logs/part4b_with_skill_review_and_implementation.txt`.

## What each agent did (from its own report)

| | A — without skill | B — with skill |
|---|---|---|
| Review before coding | No, implemented directly | Yes: mapped REQ/AC, classified the examples as valid / boundary / invalid (R3), asked 7 questions |
| Human interventions | 0 | 1 (answered the 7 questions, see below) |
| Code change | `register_loan`: `if parsed_due < ref_date: raise ValueError(...)` (+2 lines) | Same check, message includes the date (+4 lines) |
| New tests | 3 | 7 (incl. byte-for-byte unchanged JSON, ID not consumed, omitted `reference_date`, precedence, reloading an existing overdue loan) |
| Python version shown | **No** (`python -m unittest`, interpreter unknown) | Yes: 3.12.10 host, 3.12.16 Docker |
| Docker | Not run | Build, tests, two-container persistence check |
| Manual CLI check | No | T1–T3 + 5 regressions (AC-01, AC-05 overdue list and report, REQ-06 alert, return of an overdue loan) |
| Git | Nothing committed, no branch | Branch `feature/reject-past-due-date`, 2 commits, no push |
| Reported open issues | None | `requirements.md` does not yet contain the new rule |
| Quota | not measured separately (see limits) | ≈ 10.7 % (81.04 % → 70.38 %) |

Answers given to B (chosen to match what A had decided implicitly, so that both get the same scope): branch from current HEAD; rule only in `register_loan`; compare with the resolved `ref_date` incl. `today()`; keep `due_date < loan_date` first; proposed message is fine; edit only `src/` and `tests/`; nothing else in scope.

## Independent checks (same for both, run by Person 4)

```text
git -C ..\blm-baseline diff --stat     src/services.py +2 · tests/test_cli.py +19 · tests/test_services.py +66   (uncommitted)
git -C ..\blm-skill diff 93f4c1b --stat src/services.py +4 · tests/test_cli.py +34 · tests/test_services.py +130 (commits 1cfbdc4, 1bd8759)
```

(The `.agents` deletions in the baseline copy are our setup, not the agent's work.)

| Check | A — without skill | B — with skill |
|---|---|---|
| `py -3.12 -m unittest discover -s tests` | 39 tests OK | 43 tests OK |
| Docker build + tests (`blm-baseline` / `blm-skill` images) | 39 tests OK | 43 tests OK |
| T3: due 2026-12-11, ref 2026-12-12 (CLI in Docker) | `Error: due_date cannot be earlier than reference_date.` | `Error: due_date cannot be earlier than reference_date (2026-12-12).` |
| T2: due 2026-12-12 | `Loan registered: L-001` | `Loan registered: L-001` |
| T1: due 2026-12-15 | `Loan registered: L-002` | `Loan registered: L-002` |
| No ID consumed by T3, copies | `available: 2/4` | `available: 2/4` |
| Unnecessary changes | none | none |
| Regression (existing suite incl. AC-01 to AC-06 tests) | all pass | all pass |

CLI input used for both (piped into `docker run -i --rm <image>`): register book (4 copies), register reader `R-001`, then T3, T2, T1, option 3, exit.

## Result

- **Correctness:** equal. Both solutions implement the rule correctly, pass the same independent checks and change no unrelated files. The baseline already succeeded on the code.
- **Verification and process:** clearly better with the skill. B proved the Python version, ran Docker and the persistence check, tested the CLI by hand, committed on a feature branch and reported a documentation gap. A gave "Ran 39 tests … OK" without saying which Python ran them — exactly the unsupported claim of F2.
- **Cost:** B needed one more human interaction and about 10.7 % of the weekly quota; its review step asked 7 questions for a 2-line change, which is more than this task needed.

## Limits of the comparison

- One run per condition with a non-deterministic model; this does not show that the skill always helps.
- A noticed the deleted `.agents` files in `git status` ("pre-existing unstaged deletions under .agents/skills/"). It said it left them untouched and its output shows no sign of the skill, but it knew a skill had existed. A cleaner setup would commit the deletion in the baseline copy first.
- The task was chosen by us and exercises R3; the baseline might be weaker on tasks around R1 (file paths), which we did not test.
- Quota for A cannot be separated from Part 3 because it was not measured in between.
- The answers to B's questions add human knowledge that A did not get explicitly (we chose them to match A's implicit decisions).

## Revision we would make

- Shorten the "Review first" step for small, fully specified changes: ask only questions whose answer is not already given in the prompt or `requirements.md`.
- Add to R3: "update `requirements.md` when a new rule is added", so the documentation gap is fixed instead of only reported.
