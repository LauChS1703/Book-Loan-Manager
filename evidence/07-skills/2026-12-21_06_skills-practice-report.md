# Skills Practice — Turning project mistakes into a reusable workflow

**Project:** Book Loan Manager (HPI Unit 3.6 Agents Practice) · **Team:** Laura Chevarría, Álvaro Ginés, Sergio Medina, Yousef Ahmed, Daniel Betancor · **Date:** 21 December 2026
**Skill:** `.agents/skills/book-loan-change-review/` · **Agent:** Antigravity CLI 1.5.25, Gemini Helium (High)
**Commits:** start `8dd511e` (v1.1 on `develop`) → skill `e8ac461` → improvement `0397611`, `dad7292`, `93f4c1b` on `feature/skills-practice`

## 1. Starting point

From a clean checkout of `develop` (`8dd511e`) the 31 tests pass with Python 3.12.10 and inside `python:3.12-slim`. From the critical report and the evidence of the Agents Practice we chose three findings, each reproducible in the repository:

| Finding | Type | Evidence |
|---|---|---|
| **F1** The Markdown report is lost when the Docker container is replaced | Our input (spec and plan) | `src/services.py:27`; `04-docker/…_03`; skill check `RESULT: FAIL` on `8dd511e` |
| **F2** "Tests OK" reported with Python 3.14 instead of 3.12, Docker not run | Environment + unsupported agent claim | agent summaries `03-agent-v1.0/…_04/_05`; `06-v1.1/…_03` |
| **F3** A loan already overdue when it is created is accepted | Our input (missing rule) | `04-docker/…_04` (`L-006`); `requirements.md:33` |

## 2. From finding to verified result

| Previous finding | Skill rule (trigger → action → check) | Agent action | Verification result |
|---|---|---|---|
| **F1** report outside the volume | **R1** Any change that writes or moves a file → build the path from `resolve_data_dir()` → `git grep -n 'Path("' -- src` and two-container check `RESULT: PASS` | Part 3: ran the grep before coding, found `services.py:27`, moved the default report to `<data_dir>/reports/`, removed `/app/reports` from the Dockerfile, ran the two-container check | Independently: persistence check went from `FAIL` (before) to `PASS` (after); 36 tests OK on host and in Docker; AC-02 and AC-03 unchanged |
| **F2** wrong Python, no Docker | **R2** Before running or reporting tests → print the version, use `py -3.12` or Docker, never switch silently → report version line and `Ran N tests` | Part 3 and 4B: printed `Python 3.12.10` (host) and `3.12.16` (Docker) before the test runs; stated what it did not run ("NOT RUN" items) | Independent reruns matched the reported counts (36, 43). Baseline (no skill) reported "39 tests OK" without any version |
| **F3** overdue loan accepted | **R3** Change to dates/loans/validation → valid, invalid, boundary example with `reference_date` before coding; ask when the spec is silent; rejected input leaves JSON unchanged → one test per example + CLI check | Part 4B: classified the examples as valid / boundary / invalid, asked 7 questions, wrote 7 tests incl. "JSON byte-for-byte unchanged" and "ID not consumed", checked T1–T3 in the Docker CLI | Independently in Docker: T3 rejected, T2 → `L-001`, T1 → `L-002`, `available: 2/4` (no ID or copy consumed) |

## 3. The improvement (Part 3)

We defined the expected behaviour before prompting: the report goes to `<BOOK_LOAN_DATA_DIR>/reports/loan_report.md`, an explicit `output_path` still wins, content unchanged; E1 (Docker, container replaced), E2 (no variable → `data/reports/`), E3 (explicit path). The agent first reviewed in `plan` mode and asked 6 questions; we decided them (optional `data_dir` in `LibraryService`, remove `/app/reports`, update README/requirements, stay on the branch). It then made 3 commits without pushing. We inspected the diff: 2 lines in `main.py`, 12 in `services.py`, 1 in the Dockerfile, no change to report content, CLI or repositories. One trade-off remains: the service now knows the data directory, a small SRP compromise accepted for the smallest change. Deviations we recorded: one failed agent command during review, and in its own AC-01 check it used another due date than `requirements.md`.

## 4. Does the skill help? (Part 4)

Same commit (`93f4c1b`), two disposable worktrees, same agent, model, version and mode, same prompt (task: reject loans due before the reference date).

| | Without skill | With skill |
|---|---|---|
| Correct behaviour (T1–T3, independent CLI check in Docker) | yes | yes |
| Tests (independent, Python 3.12 / Docker) | 39 / 39 OK | 43 / 43 OK |
| Python version proven, Docker run, manual CLI check | no / no / no | yes / yes / yes |
| Branch and commits | none, uncommitted | own branch, 2 commits |
| Human interventions · quota | 0 · not separable | 1 · ≈ 10.7 % |

**Observed difference.** The skill did not make the code more correct: the baseline already solved the task, and both diffs are minimal. It changed *how the agent proved its result*: the version of Python, Docker, the CLI and Git discipline were present only with the skill, and only the skill run reported that `requirements.md` now misses the rule. The price was one extra round of questions and more quota.

**Out of scope.** A README-only request did not load the skill and added no test or Docker steps, so the description needed no revision.

**Limits.** One run per condition with a non-deterministic model proves nothing general. The baseline saw the deleted skill files in `git status` (it says it ignored them). Our answers to the skill run's questions added knowledge, although we chose them to match what the baseline did implicitly. The task exercised R3, not R1, where the baseline may be weaker.

## 5. A rule that helped, one that was unnecessary

- **Helped — R1 in Part 3.** The `git grep` check pointed the agent to the exact line that caused F1, and the two-container script turned a manual Docker demonstration from last time into a repeatable `FAIL → PASS`.
- **Unnecessary — R3 in Part 3.** The agent itself classified R3 as "not relevant" (no date or validation rule changed), which was correct; the rule cost nothing there.
- **Partly over-applied — "Review first" in Part 4.** Seven questions for a two-line rule whose examples were fully specified. Our revision: ask only questions not answered by the prompt or `requirements.md`, and add "update `requirements.md` when a rule is added" to R3.

## 6. What the skill keeps and what each task still needs

**Kept by the skill:** the three lessons with their evidence, the exact test and Docker commands, the persistence script, the GitFlow steps (feature branch from `develop`, no push or merge by the agent) and the required content of the completion report.

**Still supplied per task:** the expected behaviour with concrete valid / invalid / boundary examples, decisions on open questions, the scope of documentation changes, and the human independent verification. The skill does not remember previous conversations and does not make results correct by itself.

**For a teammate to reuse it:** clone the repo (the skill is versioned in `.agents/skills/`), Docker Desktop and Python 3.12 (`py -3.12` on Windows), Antigravity CLI started from the repository root; invoke `/book-loan-change-review` before a code change and run the persistence check from the repository root as shown in `SKILL.md`. On other shells the `${PWD}` mount syntax has to be adapted.

**Evidence:** `evidence/07-skills/` (files 01–05, diffs 04a/04b, `agent-logs/`, `screenshots/`).
