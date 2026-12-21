---
name: book-loan-change-review
description: >-
  Guide the implementation and review of a change to the Book Loan Manager
  application (src/, tests/, Dockerfile). Use when adding, correcting or
  removing application behaviour, validation rules, persistence or file output.
  Do not use for documentation-only edits (README, requirements wording,
  evidence files) or questions that change no code.
---

# Book Loan Manager — change review

Follow these steps in order. They encode three failures from v1.0/v1.1; the details and evidence
are in `references/lessons-learned.md`.

## Before changing code

1. Read `references/lessons-learned.md`.
2. Name the requirements the change touches (`requirements.md`, REQ-01 to REQ-06, AC-01 to AC-06) and read
   the code involved (`src/services.py` holds the rules, `src/repositories.py` the files, `src/cli.py` the menu).
3. **Review first.** Before writing code, list every ambiguity or decision the task leaves open and wait
   for the user's answer. Do not invent business rules.
4. Work on a feature branch created from `develop` (`git switch develop`, `git switch -c feature/<short-name>`).
   Never commit on `main` or `develop`.

## Development workflow — project rules

Each rule has a trigger, an action and a check you must report.

### R1 — Every written file lives in the persistent data directory (from F1)

- **Trigger:** the change writes, moves or reads any file (data, report, export), or touches the `Dockerfile` or a path constant.
- **Action:** build every output path from `resolve_data_dir()` (`BOOK_LOAN_DATA_DIR`, `/app/data` in Docker). Do not add new paths relative to the working directory such as `Path("reports")`. If a file must live elsewhere, say which volume mounts it and update the README Docker section.
- **Check:** `git grep -n 'Path("' -- src` shows no new relative output path, and the two-container check below prints `RESULT: PASS`.

### R2 — Tests are run and reported with Python 3.12 (from F2)

- **Trigger:** before running tests and before reporting any test result.
- **Action:** run `python --version` first (on Windows use `py -3.12`). If 3.12 is not available, stop and say so, then run the suite inside Docker instead. Never switch to another version silently.
- **Check:** the report quotes the version line (`Python 3.12.x`), the exact command and the `Ran N tests … OK` line. N must be at least 31 plus the tests you added.

### R3 — Every new rule gets valid, invalid and boundary examples (from F3)

- **Trigger:** the change adds or modifies a rule about dates, loans, limits or input validation.
- **Action:** before coding, write one valid, one invalid and one boundary example, expressed with an explicit `reference_date`. If `requirements.md` does not decide a case, ask. Add one unit test per example. A rejected operation must not change `books.json`, `readers.json` or `loans.json`.
- **Check:** the new tests exist and pass; for the invalid example the CLI prints `Error: …`, `available_copies` is unchanged and the next loan still gets the next free ID.

## Verification

Run these commands from the repository root and report their output.

1. Tests with Python 3.12:
   ```
   py -3.12 --version
   py -3.12 -m unittest discover -s tests
   ```
   (Linux/macOS: `python3.12 -m unittest discover -s tests`.)
2. Docker build and tests (the reference environment):
   ```
   docker build -t book-loan-manager .
   docker run --rm book-loan-manager python -m unittest discover -s tests
   ```
3. Two-container persistence check (R1, AC-06). Use a new volume name each time; run from the repository root in PowerShell:
   ```
   docker volume create blm_check
   docker run --name blm_check_a -v blm_check:/app/data -v "${PWD}/.agents/skills/book-loan-change-review/scripts:/checks:ro" book-loan-manager python /checks/persistence_check.py write
   docker rm blm_check_a
   docker run --rm -v blm_check:/app/data -v "${PWD}/.agents/skills/book-loan-change-review/scripts:/checks:ro" book-loan-manager python /checks/persistence_check.py verify
   ```
   Expected: four `PASS` lines and `RESULT: PASS`.
4. Acceptance examples: rerun AC-01 to AC-06 that the change can affect, plus the examples defined for R3, by hand in `docker run -it --rm -v <volume>:/app/data book-loan-manager`.
5. Regressions: check at least two existing behaviours the change could break (for example AC-01 loan registration and AC-05 report statuses).

If you cannot run a step (no Docker, no Python 3.12), write "NOT RUN" and the reason. Do not mark it as passed.

## Completion

Finish with a report that contains:

- branch name and the commits you made (one commit per logical step; do not push, do not merge);
- changed files and why;
- for each rule R1–R3: applied / not relevant, and the check result;
- every command you ran with its real output (Python version, `Ran N tests`, Docker and persistence check);
- acceptance examples and regression checks with expected vs. actual result;
- unresolved issues, decisions you need from the team, and anything you did not verify.
