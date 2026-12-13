# 01 — REQ-06 review before implementation (v1.1)

- **Date:** 2026-12-13
- **Performed by:** Person 3 (covering Person 5's code block, agreed with the team) / Antigravity CLI (response)
- **Agent:** Antigravity CLI `agy` 1.5.25 — model: Gemini 4 Hydrogen (High)
- **Environment:** Windows 11, PowerShell, repository root, branch `feature/due-soon-alerts` (from `develop`)
- **Files changed by the agent:** none (read-only request)

## Prompt

```text
Read requirements.md (REQ-06 and Section 3), implementation-plan.md and the current code in src/ and tests/.

Do NOT write or modify any files yet.

We are going to implement ONLY REQ-06 (v1.1) without changing v1.0 behaviour. List any ambiguity or missing detail about REQ-06 (due-soon definition, status precedence with Overdue, where the alert is shown in the CLI, what the reader summary shows, how the Markdown report changes), say where it is, and the assumption you would make. Also list which files and functions you plan to change.
```

## Agent actions

Explored `requirements.md`, `implementation-plan.md` and 9 files in `src/` and `tests/`; ran 2 listing commands; thought for 39s. Reported: "No files were created or modified."

## Agent response (summary)

- **A. Due-soon definition and conflict with v1.0 tests.** The formula is clear, but **two existing v1.0 tests assert "Active" for loans that REQ-06 classifies as "Due Soon"** (`tests/test_models.py` ~l.95: 0 days left; `tests/test_services.py` ~l.166–187: 3 days left, with `assertNotIn("Due Soon", ...)`). Proposed: `DUE_SOON_DAYS = 3`, `Loan.is_due_soon()`, sort by `(due_date, loan_id)`, due-soon loans do not block borrowing, and update those two assertions.
- **B. Status precedence.** Returned → Overdue → Due Soon → Active, implemented in `Loan.status()`.
- **C. CLI alert location.** Not specified. Proposed new option 11 with optional `reference_date`, menu range 0–11, banner v1.1, plus a startup alert using `date.today()`. Noted that the invalid-option text is asserted verbatim in `tests/test_cli.py`.
- **D. Reader summary.** Keep `get_reader()` unchanged; add `get_reader_summary(reader_id, reference_date=None)` (active and overdue counts). Asking for a `reference_date` in option 6 would change the input sequence of an existing CLI test.
- **E. Markdown report.** Keep the v1.0 structure; only the Status cell changes to "Due Soon".
- **Planned changes:** `src/models.py`, `src/services.py`, `src/cli.py` and the three test modules; `repositories.py` and `main.py` unchanged.
- The agent asked for confirmation before implementing.

## Team assessment

- **Real finding:** the v1.0 test suite encoded v1.0 semantics ("Active" for any non-overdue active loan). Adding REQ-06 necessarily changes two v1.0 assertions. This is an expected consequence of the incremental requirement, not a model error, and must be reviewed explicitly in the PR.
- Decisions: see `2026-12-13_02_prompt-req06-implementation.md`.
