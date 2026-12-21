# Evidence — Book Loan Manager (HPI Unit 3.6)

This folder keeps the real evidence of how the project was specified, planned, built with Antigravity CLI (`agy`), verified and released. It is the source for the critical report and the presentation.

**Rules**

- Only real evidence: commands, outputs, screenshots, prompts and agent responses that actually happened. Nothing is invented.
- Keep what went well and what went wrong.
- File names start with the date and an order number: `YYYY-MM-DD_NN_short-description.ext`.
- Each entry in the index says who performed the action (Person 1–5 or the agent).

**Team roles:** Person 1 – Requirements & GitFlow · Person 2 – Plan & SOLID audit · Person 3 – Implementation with `agy` · Person 4 – Docker & tests · Person 5 – v1.1, report & slides (see `TEAM_GUIDE.md`).

## Folders

| Folder | Phase | Content |
|---|---|---|
| `01-requirements/` | Specify | Evidence about `requirements.md` and its revisions. |
| `02-plan/` | Plan | Reviews and corrections of `implementation-plan.md`. |
| `03-agent-v1.0/` | Delegate | Prompts sent to `agy`, agent responses, test outputs and manual changes for v1.0. |
| `04-docker/` | Package & verify | `docker build`/`run` outputs, tests inside Docker, acceptance checks AC-01 to AC-06, persistence check. |
| `05-gitflow/` | GitFlow | Branches, commits, pull requests, reviews, tags and deviations from GitFlow. |
| `06-v1.1/` | Change | REQ-06 implemented in a new branch and the v1.1 release. |
| `07-skills/` | Skills Practice | Project skill `book-loan-change-review`, report-path fix with the skill, comparison with and without the skill, report. |

## Index

| Date | File | Phase | Performed by | Description |
|---|---|---|---|---|
| 2026-12-10 | `05-gitflow/2026-12-10_01_plan-and-readme-pushed-to-main.png` | GitFlow | Person 2 (captured by Person 1) | **GitFlow deviation:** `implementation-plan.md` and `README.md` were pushed directly to `main` (commits `977ba03`, `faec47b`) instead of a feature branch created from `develop`. |
| 2026-12-10 | `05-gitflow/2026-12-10_02_plan-and-readme-pushed-to-main-partial-view.png` | GitFlow | Person 2 (captured by Person 1) | Partial view of the same deviation. |
| 2026-12-10 | `05-gitflow/2026-12-10_03_compare-develop-main-before-pr1.png` | GitFlow | Person 1 | Comparison `base: develop ← compare: main` before PR #1: 4 commits on `main` not in `develop` (`23a9d2c`, `c96afda` on `README.md` by Person 1; `977ba03`, `faec47b` by Person 2) and a merge conflict in `README.md`. Resolved in PR #1 (`chore: sync develop with main`, merge commit `a07318b`). |
| 2026-12-10 | `02-plan/2026-12-10_01_person1-review-of-implementation-plan.pdf` | Plan | Person 1 | Review of `implementation-plan.md` (`revision_persona2_plan_es.pdf`) asking for 4 adjustments before implementation. |
| 2026-12-10 | Commit `08d73b2`, PR #2 | Plan | Person 3 (requested by Person 1) | The 4 adjustments were applied in `feature/update-plan` (steps linked to REQ-01–REQ-05, REQ-06 out of v1.0 scope, full test command, `Reader` entity, `reference_date`, Markdown report, `BOOK_LOAN_DATA_DIR`). |
| 2026-12-11 | Merge commit `2d6a101` | Plan / GitFlow | Person 1 | PR #2 reviewed and merged into `develop`. Implementation can start. |
| 2026-12-12 | `03-agent-v1.0/2026-12-12_01_prompt-ambiguities.md` | Delegate | Person 3 + agent | First prompt: the agent lists 11 ambiguities without writing code (finding: ID generation misplaced in our plan). |
| 2026-12-12 | `03-agent-v1.0/2026-12-12_02_prompt-implementation.md` | Delegate | Person 3 + agent | Decisions on the 11 points and v1.0 implementation: 7 commits (`6d0aea7`–`9ac7712`), 27 tests reported OK by the agent with Python 3.14. |
| 2026-12-12 | `03-agent-v1.0/2026-12-12_03_independent-verification.md` | Verify | Person 3 | Independent checks: tests with Python 3.12, AC-01 to AC-05, corrupted JSON, launch command, design findings. AC-06 pending (Person 4). |
| 2026-12-12 | `04-docker/2026-12-12_01_docker-build-and-tests.md` | Package & verify | Person 4 | Image built from the `Dockerfile` (`python:3.12-slim`); exact README test command run inside Docker: 27 tests OK. |
| 2026-12-12 | `04-docker/2026-12-12_02_ac06-persistence-container-replacement.md` | Package & verify | Person 4 | **AC-06 PASS:** book, reader and loan created in container `blm1`, container removed, all data present in new container `blm2` with the same volume `book_data`. |
| 2026-12-12 | `04-docker/2026-12-12_03_finding-report-not-in-volume.md` | Package & verify | Person 4 | **Finding:** `loan_report.md` is written to `/app/reports`, outside the volume, and is lost when the container is replaced (confirms Person 3's finding 4 in Docker). Cause: unclear input in our spec/plan. |
| 2026-12-12 | `04-docker/2026-12-12_04_acceptance-ac01-ac05-in-docker.md` | Package & verify | Person 4 | AC-01 to AC-05 checked manually in the CLI inside Docker: all PASS with clear error messages; two observations on the spec (loan accepted already overdue, validation only after all prompts). |
| 2026-12-12 | `04-docker/2026-12-12_05_loan-report-from-container-1.md` | Package & verify | Person 4 | Report copied with `docker cp` from container `blm1` before removing it (evidence for `03`). |
| 2026-12-12 | `04-docker/2026-12-12_06_loan-report-ac05.md` | Package & verify | Person 4 | Report exported in container `blm3` for AC-05 (Returned / Active / Overdue, contact details). |
| 2026-12-13 | 02-plan/2026-12-13_02_solid-audit-v1.0.md | Plan / Audit | Person 1 (notes from Person 3) | SOLID and architecture audit of v1.0 (`_JsonCollectionStore[T]`, duplicated `Book` reconstruction in `services.py`, manual two-file rollback). Handed over to Person 5 for the critical report without modifying verified code. |
| 2026-12-13 | `06-v1.1/2026-12-13_01_prompt-req06-review.md` | Change v1.1 | Person 3 + agent | REQ-06 review before coding: the agent found that 2 v1.0 tests conflict with the new Due Soon status. |
| 2026-12-13 | `06-v1.1/2026-12-13_02_prompt-req06-implementation.md` | Change v1.1 | Person 3 + agent | Team decisions and REQ-06 implementation: 4 commits (`941ff48`–`95236e0`), 31 tests reported OK with Python 3.14. |
| 2026-12-13 | `06-v1.1/2026-12-13_03_independent-verification.md` | Verify v1.1 | Person 3 | Independent checks with Python 3.12: boundaries 0/3/4 days, overdue, returned, reader summary, report. |
| 2026-12-12 | `03-agent-v1.0/2026-12-12_04_agent-final-summary-part1.png`, `..._05_...part2.png` | Delegate | Agent (captured by Person 3) | Screenshots of the agent's final v1.0 summary (commits, 27 tests OK, Python 3.14 note, Docker not verified). |
| 2026-12-13 | `06-v1.1/2026-12-13_04_docker-tests-and-quota.md` | Verify v1.1 | Person 3 | Docker build and 31 tests OK inside the container (Python 3.12); agent quota: 39% left after 4 prompts. |
| 2026-12-13 | `06-v1.1/2026-12-13_05_agent-final-summary-part1.png`, `..._06_...part2.png` | Change v1.1 | Agent (captured by Person 3) | Screenshots of the agent's final v1.1 summary, including the list of modified v1.0 tests. |
| 2026-12-21 | `07-skills/2026-12-21_00_plan-and-prompts.md` | Skills Practice | Person 4 | Plan, task definitions with examples and prompts for Parts 1–4. |
| 2026-12-21 | `07-skills/2026-12-21_01_starting-state-and-findings.md` | Skills Practice | Person 4 | Clean start on `8dd511e` (31 tests OK, Python 3.12 and Docker); F1 reproduced with the skill's check (`RESULT: FAIL`); findings F1–F3. |
| 2026-12-21 | `07-skills/2026-12-21_02_skill-created-and-loaded.md` | Skills Practice | Person 4 + agent | Skill committed (`e8ac461`), discovered as `/book-loan-change-review`, explicitly invoked; agent lists the skill files and applies R1–R3; quota. |
| 2026-12-21 | `07-skills/2026-12-21_03_improvement-report-in-volume.md` | Skills Practice | Agent (commits `0397611`–`93f4c1b`), verified by Person 4 | Report written to `<BOOK_LOAN_DATA_DIR>/reports/`; independent check: persistence `FAIL` → `PASS`, 36 tests OK host and Docker, AC-02/AC-03 regressions OK. |
| 2026-12-21 | `07-skills/2026-12-21_04_comparison-with-and-without-skill.md`, `…_04a_baseline-without-skill.diff`, `…_04b_with-skill.diff` | Skills Practice | Agent (two runs), verified by Person 4 | Same task on `93f4c1b` with and without the skill: equal correctness, better verification and Git discipline with the skill, 1 extra intervention and ≈10.7 % quota. |
| 2026-12-21 | `07-skills/2026-12-21_05_out-of-scope-request.md` | Skills Practice | Agent, observed by Person 4 | README-only request: skill not loaded, no extra steps. |
| 2026-12-21 | `07-skills/2026-12-21_06_skills-practice-report.md` | Skills Practice | Person 4 | Report: finding → rule → agent action → verification, comparison, limits, reuse. |
| 2026-12-21 | `07-skills/agent-logs/`, `07-skills/screenshots/` | Skills Practice | Agent (captured by Person 4) | Full agent transcripts and screenshots (skill discovery, quota, permission requests). |
