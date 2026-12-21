# Lessons learned from Book Loan Manager v1.0 / v1.1

Three findings from the Agents Practice (Unit 3.6). Each one is backed by files in this repository.
Starting point for the Skills Practice: `main` after the v1.1 release (REQ-01 to REQ-06, 31 tests).

| # | Finding | Type | Rule in SKILL.md |
|---|---|---|---|
| F1 | The Markdown report is lost when the Docker container is replaced | Our input (spec + plan) | R1 |
| F2 | "Tests OK" reported with Python 3.14 instead of the required 3.12 | Environment + unsupported claim | R2 |
| F3 | A loan that is already overdue on the day it is created is accepted | Our input (missing rule) | R3 |

---

## F1 — Report written outside the Docker volume

**Expected.** REQ-05 asks for a report in `reports/loan_report.md`; §6 of `requirements.md` asks that data survive container replacement with `-v book_data:/app/data`. After replacing the container, the exported report should still be available.

**Actual.** The report is written to `/app/reports/loan_report.md`, outside the volume. Books, readers and loans survive a new container, the report does not.

**Evidence.**
- `src/services.py` line 27: `DEFAULT_REPORT_PATH = Path("reports") / "loan_report.md"` — a path relative to the working directory, not to `BOOK_LOAN_DATA_DIR`.
- `Dockerfile`: `RUN mkdir -p /app/data /app/reports`, volume only on `/app/data`.
- `evidence/04-docker/2026-12-12_03_finding-report-not-in-volume.md`: report copied out of container `blm1` with `docker cp`; after `docker rm blm1`, `ls -la /app/reports` in a new container is empty.
- Reproducible: `scripts/persistence_check.py` (`write` in one container, `verify` in another) prints `FAIL report persisted at /app/data/reports/loan_report.md`.

**Cause (demonstrated).** Our specification and plan separated the data folder from the report folder (`implementation-plan.md` line 235: "the report … is not part of the stored data"), and the Docker strategy only mentioned a data volume. We also told the agent not to add a reports environment variable. The agent followed the input literally.

**Why the tests missed it (demonstrated).** All tests use `tempfile.TemporaryDirectory()` and never run against the real container folders.

**Preventive instruction.** Every file the application writes must be placed under the directory returned by `resolve_data_dir()` (or a path that is explicitly mounted and documented). Do not add new paths relative to the working directory.

**Check.** Two-container check with a fresh volume: `persistence_check.py write` in container A, `docker rm` A, `persistence_check.py verify` in container B → `RESULT: PASS`.

---

## F2 — Tests reported as passing with the wrong Python version

**Expected.** Tests run with Python 3.12 (required in `requirements.md` and used in the `Dockerfile`), and the agent reports the exact command and result.

**Actual.** On Windows, `python` pointed to the Microsoft Store alias; two agent commands failed, the agent found another interpreter and reported "27 tests OK" using Python 3.14.7 (v1.0). The same happened in v1.1. The agent did not run Docker.

**Evidence.**
- `evidence/03-agent-v1.0/2026-12-12_04_agent-final-summary-part1.png` and `..._05_...part2.png` (agent summary: Python 3.14, Docker not verified).
- `evidence/06-v1.1/2026-12-13_03_independent-verification.md`, finding 2.
- Re-verification with CPython 3.12.16: `evidence/03-agent-v1.0/2026-12-12_03_independent-verification.md`; inside Docker: `evidence/04-docker/2026-12-12_01_docker-build-and-tests.md`.

**Cause.** Demonstrated: environment (PATH and the Windows alias). Hypothesis: the agent treats "some Python ran the tests" as success because nothing in its instructions pinned the version.

**Preventive instruction.** Print the interpreter version before running tests; use Python 3.12 (`py -3.12` on Windows) or run the tests inside the Docker image. If 3.12 is not available, say so instead of switching versions silently. Never report "tests OK" without the command, the version and the `Ran N tests` line.

**Check.** The completion report contains `Python 3.12.x`, the exact command and the `Ran N tests … OK` line; the same suite passes inside `python:3.12-slim`.

---

## F3 — A loan that is overdue on the day it is created is accepted

**Expected.** A library should not create a loan whose due date has already passed.

**Actual.** In Docker, `L-006` (loan `2026-12-01`, due `2026-12-05`) was accepted on `2026-12-12`, although it was overdue at the moment it was created.

**Evidence.**
- `evidence/04-docker/2026-12-12_04_acceptance-ac01-ac05-in-docker.md`, "Observations" and full log (`Loan registered: L-006 (due 2026-12-05)`).
- `requirements.md` line 33: the only date rule is `due_date >= loan_date`.
- `src/services.py`, `register_loan`: no comparison between `due_date` and `reference_date`.

**Cause (demonstrated).** A gap in our specification, not an agent error: the rule was never written, so neither the agent nor its tests checked it. The critical report lists it as a "rule we forgot".

**Preventive instruction.** For every new or changed rule that involves dates or validation, write one valid, one invalid and one boundary example relative to `reference_date` before coding. If the specification does not decide a case, stop and ask instead of choosing. A rejected input must not change the stored JSON.

**Check.** One test per example; manual CLI check of the invalid example shows an error, `available_copies` is unchanged and no loan ID is consumed.

---

## What worked and must be kept

- **Review before implementation.** A read-only prompt ("list every ambiguity, do not write code") found 11 ambiguities in v1.0, including our own ID-generation mistake (`evidence/03-agent-v1.0/…_01_prompt-ambiguities.md`), and a test conflict in v1.1. It also saved agent quota (4 prompts used about 61 % of the weekly free quota).
- **The agent commits only on feature branches; humans push, open pull requests and merge.**
