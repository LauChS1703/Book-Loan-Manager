# 02 — Decisions and REQ-06 implementation (v1.1)

- **Date:** 2026-12-13
- **Performed by:** Person 3 (prompt and decisions) / Antigravity CLI (implementation, tests, commits)
- **Agent:** Antigravity CLI `agy` 1.5.25 — model: Gemini 4 Hydrogen (High)
- **Branch:** `feature/due-soon-alerts` · **Input:** `7c3e68e` (develop) · **Output:** `95236e0`
- **Manual code changes by the team:** none

## Prompt

```text
Thanks. Decisions:

A. Accepted: DUE_SOON_DAYS = 3, Loan.is_due_soon(), sort by (due_date, loan_id), due-soon loans do NOT block borrowing. Update the two conflicting v1.0 assertions (use a due date more than 3 days away to test "Active", and add "Due Soon" cases for 0..3 days).
B. Accepted: Returned -> Overdue -> Due Soon -> Active, inside Loan.status().
C. Add menu option 11 "Due-soon loan alerts" with an optional reference_date (Enter = today), the 0-11 range message and the (v1.1) banner. Do NOT add any automatic alert at startup.
D. Keep get_reader() unchanged and add get_reader_summary(reader_id, reference_date=None) returning the reader, active loan count and overdue loan count only. Option 6 must ask for an optional reference_date (Enter = today) after a valid reader_id; update the CLI test input accordingly.
E. Accepted: only the Status cell changes to "Due Soon".

Now implement REQ-06 with these decisions:
- Keep the existing design (Repository + Service Layer). No new patterns or layers. Python 3.12 standard library only.
- Add tests for REQ-06 with explicit reference_date values, including the limits: 0 days, 3 days, 4 days, overdue and returned.
- Update README.md with the v1.1 feature and the new menu option.
- Run `python -m unittest discover -s tests` and show me the real final output. All tests must pass.
- We are on feature/due-soon-alerts. Make small commits with clear messages mentioning REQ-06 (one for models/services, one for CLI, one for tests if separate, one for README). Do NOT push, merge or switch branches. Do not touch requirements.md, implementation-plan.md, TEAM_GUIDE.md or evidence/.

At the end, summarize files changed, commits, the exact list of v1.0 tests you modified and why, test result, and anything you are unsure about.
```

**Why no startup alert (decision C):** an alert at startup would depend on `date.today()` and make CLI tests non-deterministic; it also adds behaviour not required by REQ-06.

## Agent claims (final summary)

- Edited 7 files: `src/models.py`, `src/services.py`, `src/cli.py`, the three test modules and `README.md`.
- 4 commits: `941ff48` (models/services), `f008055` (CLI), `bf7d54c` (tests), `95236e0` (README).
- **v1.0 tests modified (4):** `test_valid_loan_and_statuses` (Active moved to 4 days, Due Soon at 3 and 0 days); `test_ac05_export_markdown_report_with_statuses_and_contact_details` (L-002 moved to 4 days, added Due Soon loans, removed `assertNotIn("Due Soon")`); `test_full_cli_flow_...` (extra empty input for the new reference_date prompt); `test_invalid_inputs_...` (message "0 to 10" → "0 to 11").
- Tests: `Ran 31 tests in 0.996s — OK`, again with **Python 3.14.7** because `python` resolved to the Windows Store alias. Python 3.12/Docker not re-run by the agent.
- It left our untracked evidence file untouched.
