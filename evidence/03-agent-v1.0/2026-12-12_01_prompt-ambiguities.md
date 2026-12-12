# 01 — Ambiguity review before implementation

- **Date:** 2026-12-12
- **Performed by:** Person 3 (prompt) / Antigravity CLI (response)
- **Agent:** Antigravity CLI `agy` 1.5.25 (Google OAuth, free plan) — model: Gemini 4 Hydrogen (High)
- **Environment:** Windows 11, PowerShell, repository root `Book-Loan-Manager/`, branch `feature/core-app`
- **Input commit:** `0a037db` (develop at `2d6a101` + evidence folder)
- **Files changed by the agent:** none (read-only request)

## Prompt

```text
Read requirements.md and implementation-plan.md in this repository.

Do NOT write or modify any code or files yet.

List every ambiguity, contradiction or missing detail you find between the two documents that would affect the implementation of v1.0 (REQ-01 to REQ-05 only; REQ-06 is out of scope for now). For each one, say where it is (file and section), why it is a problem, and what assumption you would make if we do not answer.

Also tell me exactly how you plan to run the application and the tests, given the src/ and tests/ folder structure.
```

## Agent actions (as shown by the CLI)

- Thought for 27.4s; explored 2 files (`requirements.md`, `implementation-plan.md`); ran 2 commands (including `Get-ChildItem -Force | Select-Object Name, PSIsContainer`); thought for 19s.
- Reported: "No files were created or modified."

## Agent response (summary of the 11 findings)

1. **Package import convention / launch command (`src/` vs `tests/`).** Neither document says whether the app runs as `python -m src.main` or `python src/main.py`; the wrong choice breaks imports. Assumption: package-qualified imports (`from src.models import ...`) and `python -m src.main` from the repository root.
2. **Configurable reports path (REQ-05).** Requirements allow "a configurable reports path"; the plan defines none. Assumption: default `reports/loan_report.md`, optional `BOOK_LOAN_REPORTS_DIR`, optional `output_path` parameter for tests.
3. **`reference_date` when registering a loan.** Requirements §3 lists it for listings/report only, §5 and the plan use it for the overdue block on new loans. Assumption: optional `reference_date` on `register_loan`, `list_overdue_loans` and `export_loan_report`, defaulting to `date.today()`.
4. **Scope of "view books and readers" / "querying a reader".** Not specified which listings and lookups v1.0 needs. Assumption: list all books, list available books, list all readers, view one reader by ID (without REQ-06 loan counts).
5. **Where sequential IDs are generated.** The plan assigns ID generation to `models.py`, but models cannot see persisted data, so IDs would reset after a restart or container replacement (AC-06). Assumption: services/repository generate the next ID from persisted records (max + 1, `R-{n:03d}`).
6. **Field validation edge cases.** ISBN format, email case/edge cases, phone with spaces, edition normalization, initial `available_copies`, date upper bounds and late returns are open. Assumptions: non-empty ISBN without checksum; case-insensitive unique email; strict `^\+?\d{7,15}$` phone; lowercase edition; `available_copies = total_copies` on creation; strict ISO dates; late and future dates allowed.
7. **Duplicate return consistency.** Validate both `return_date is None` and `available_copies < total_copies` before writing.
8. **Corrupted JSON detection.** Validate all files at startup; non-list or invalid records count as malformed; clear error and non-zero exit without modifying files.
9. **Repository granularity and multi-file writes.** Three small `typing.Protocol` repositories; validate before writing; atomic writes (temp file + `os.replace`).
10. **Markdown report format.** Assumption: `# Loan Report` with the reference date, table sorted by `loan_id`, `-` for missing return date, statuses Returned/Overdue/Active only, "No loans recorded." when empty.
11. **CLI menu and error handling.** Numbered menu (1–9, 0 to exit); domain errors shown and back to the menu; clean exit on 0, EOF or Ctrl+C.

**Proposed run commands:** `python -m unittest discover -s tests` and `python -m src.main` from the repository root; Docker: `docker build -t book-loan-manager .`, `docker run --rm book-loan-manager python -m unittest discover -s tests`, `docker run -it --rm -v book_data:/app/data book-loan-manager` (WORKDIR `/app`, `ENV BOOK_LOAN_DATA_DIR=/app/data`, `CMD ["python", "-m", "src.main"]`).

## Team assessment (Person 3)

- The agent read only the two documents and did not modify files, as requested.
- **Finding #5 is a real weakness of our plan** (unclear input, not a model limitation): `implementation-plan.md` §2.1 places ID generation in `models.py`, which would break persistence of IDs across restarts.
- Finding #1 confirms the launch-command gap already suspected by the team before running the agent.
- Decisions taken on each point: see `2026-12-12_02_prompt-implementation.md`.
