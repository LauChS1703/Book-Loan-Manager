# 02 — Decisions on ambiguities and v1.0 implementation

- **Date:** 2026-12-12
- **Performed by:** Person 3 (prompt and decisions) / Antigravity CLI (implementation, tests, commits)
- **Agent:** Antigravity CLI `agy` 1.5.25 — model: Gemini 4 Hydrogen (High)
- **Environment:** Windows 11, PowerShell, repository root, branch `feature/core-app`
- **Input commit:** `9a16cad` · **Output commit:** `9ac7712`
- **Manual code changes by the team:** none

## Prompt

```text
Thank you. These are our decisions on your 11 points:

1. Accepted: package-qualified imports (from src.x import ...) and `python -m src.main` from the repository root.
2. Use only the default reports/loan_report.md, created if missing, plus an optional output_path parameter on the export method for tests. Do NOT add a new environment variable.
3. Accepted: optional reference_date on register_loan, list_overdue_loans and export_loan_report, default date.today().
4. Accepted: list all books, list available books, list all readers, view one reader by ID (no REQ-06 counts).
5. Accepted: models receive IDs as fields; the service layer generates the next ID from persisted records (max + 1, R-{n:03d} / L-{n:03d}).
6. Accepted as proposed.
7. Accepted.
8. Accepted.
9. Accepted: three small Protocols and atomic writes (temp file + os.replace). Nothing more complex.
10. Accepted.
11. Accepted.

Now implement v1.0 (REQ-01 to REQ-05 only, NOT REQ-06) following implementation-plan.md, steps 2 to 9, in order:
- Keep the design proportional: only the Repository and Service Layer patterns from the plan. No Singleton, Factory, Observer, MVC or extra layers.
- Python 3.12 standard library only.
- Write the tests in tests/, covering AC-01 to AC-05, using temporary directories and explicit reference_date values.
- Create the Dockerfile (WORKDIR /app, ENV BOOK_LOAN_DATA_DIR=/app/data, CMD ["python", "-m", "src.main"]) and update README.md with the exact local and Docker commands to build, run and test.
- Run `python -m unittest discover -s tests` and fix any failure. Show me the real final output.
- We are on the branch feature/core-app. Make one git commit per plan step with a clear message (e.g. "feat: add data models (REQ-01, REQ-02)"). Do NOT push, do NOT merge and do NOT switch branches.
- Do not touch requirements.md, implementation-plan.md, TEAM_GUIDE.md or the evidence/ folder.

When you finish, give me a summary: files created, commits made, test result, and anything you could not do or are unsure about.
```

## Agent actions (as shown by the CLI)

- Thought for 1m 15s; explored `README.md`; ran 4 commands, **2 of them failed** (`Get-Command python` and a call to the Python executable): bare `python` resolved to the Windows Store alias.
- 33 further actions (19 edits, 14 commands, **2 failed**); edited `Dockerfile`, `.gitignore`, `README.md`; ran `git status` and `git log`.

## Agent claims (final summary)

- Created `src/` (`models.py`, `repositories.py`, `services.py`, `cli.py`, `main.py`), `tests/` (4 test modules), `Dockerfile`, `.gitignore`, `data/.gitkeep`, `reports/.gitkeep`; updated `README.md`.
- 7 commits, one per step: `6d0aea7` (step 2), `85edc0f` (3), `3cc6247` (4), `1a0bf00` (5), `320993d` (6), `5f337c4` (7), `9ac7712` (8). Step 9 = test run, no commit.
- Tests: `Ran 27 tests in 0.492s — OK`, executed with `C:\Users\Universidad\AppData\Local\Python\bin\python.exe` (**Python 3.14.7, not 3.12**).
- Not verified by the agent: Docker build/run and AC-06.

The independent checks of these claims are in `2026-12-12_03_independent-verification.md`.
