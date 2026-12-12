# 03 — Independent verification of v1.0 (not relying on the agent's claims)

- **Date:** 2026-12-12
- **Performed by:** Person 3 (with an AI assistant used only for reviewing, not for writing application code)
- **Code verified:** commit `9ac7712` on `feature/core-app`, exported with `git archive` to a clean folder
- **Interpreter:** CPython **3.12.16** (Linux) — the version required by `requirements.md`

## 1. Git history (agent claim: 7 commits, one per step) — CONFIRMED

```text
9ac7712 docs: add Dockerfile and update README with local and Docker commands (REQ-04)
5f337c4 feat: wire application entrypoint in main.py (REQ-01 to REQ-05)
320993d feat: add numbered console CLI (REQ-01 to REQ-05)
1a0bf00 feat: add Markdown loan report export (REQ-05)
3cc6247 feat: add business services for catalog, loans, and listings (REQ-01, REQ-02, REQ-03)
85edc0f feat: add repository protocols and JSON persistence (REQ-04)
6d0aea7 feat: add data models and format validation (REQ-01, REQ-02)
```

The agent committed only to `feature/core-app`, did not push, did not merge and did not touch `requirements.md`, `implementation-plan.md`, `TEAM_GUIDE.md` or `evidence/` (`git diff --stat 9a16cad 9ac7712`: 17 files, all in `src/`, `tests/`, `Dockerfile`, `.gitignore`, `README.md`, `data/`, `reports/`).

## 2. Test suite with Python 3.12 (agent ran it with 3.14) — CONFIRMED

```text
$ python3.12 -m unittest discover -s tests
...........................
Ran 27 tests in 0.313s
OK
```

## 3. Acceptance examples checked with our own script (not the agent's tests)

| Check | Result |
|---|---|
| AC-01: book 978-0-13-235088-4 (2 copies), Ana López → R-001, loan → L-001, available 1 | PASS |
| AC-02: return L-001 → available 2; second return rejected, `loans.json` unchanged | PASS |
| AC-03: unknown R-999, unknown ISBN 000, book with 0 copies | PASS (all rejected) |
| AC-04: year 2099, email "invalid", phone "123", due 2026-02-30, date 09/12/2026, 5th active loan, reader with overdue loan | PASS (all rejected with clear messages) |
| Extra: return before loan date, invalid edition, duplicate ISBN, duplicate email with different case | PASS (all rejected) |
| AC-05: overdue list for 2026-12-25 = [L-002]; report has contact details and Returned/Overdue/Active | PASS |
| Persistence across new service instances | PASS |
| Malformed `books.json` at startup → clear error, exit code 1, file not overwritten | PASS |
| `python -m src.main` starts the numbered menu (1–10, 0 exit) and creates the 3 JSON files | PASS |
| No REQ-06 code (`grep` for due-soon/summary in `src/`) | PASS (none found) |
| AC-06 (Docker persistence) | NOT YET VERIFIED — Person 4 |

## 4. Findings and limitations (real, for the report)

1. **Environment issue (not a model limitation):** on Windows, `python` resolved to the Microsoft Store alias, so 2 agent commands failed. The agent found another interpreter and ran the tests with **Python 3.14.7**, not 3.12 as required. It reported this honestly. We re-ran everything with 3.12.16: same result.
2. **Unclear input from our plan:** `implementation-plan.md` §2.1 placed ID generation in `models.py`. The agent detected that this would break IDs after a restart and proposed moving it to the service layer; we accepted. (See `01`.)
3. **Launch command limitation:** `python src/main.py` fails with `ModuleNotFoundError: No module named 'src'`; only `python -m src.main` works. This matches our decision #1 and the README, but it is easy to get wrong.
4. **Report location in Docker:** the report is written to `reports/` relative to the working directory (`/app/reports` in the container), which is **not** in the data volume. It disappears when the container is replaced and must be copied out (e.g. `docker cp`). Not required by AC-06, but a real limitation to check in Docker.
5. **Design notes for the SOLID audit (Person 2):**
   - The agent added a generic helper class `_JsonCollectionStore[T]` behind the three JSON repositories. It removes duplication but is an extra abstraction not described in the plan.
   - In `services.py`, `Book` objects are rebuilt field by field in `register_loan` and `return_book` (duplicated code; `dataclasses.replace` would be simpler).
   - Two-file updates (book + loan) use a manual rollback in `try/except` instead of a single transaction.
