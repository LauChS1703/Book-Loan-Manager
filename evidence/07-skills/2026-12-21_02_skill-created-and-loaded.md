# 02 — Skill created, discovered and loaded (Part 2)

- **Skill:** `.agents/skills/book-loan-change-review/`
  - `SKILL.md` — instructions: before changing code, rules R1–R3 (trigger, action, check), verification commands, completion report
  - `references/lessons-learned.md` — findings F1–F3 with evidence
  - `scripts/persistence_check.py` — repeatable two-container check used by R1 and AC-06 (only public `LibraryService` API, no change to the app)
- **Commit:** `e8ac461` on `feature/skills-practice` ("feat(skill): add book-loan-change-review project skill and lessons learned")
- **Agent:** Antigravity CLI **1.5.25**, model **Gemini Helium (High)**, account on the Antigravity Starter Quota. (In the Agents Practice, Person 3 used Gemini 4 Hydrogen.) The update prompt to 1.5.31 was dismissed so that all runs use the same version.

## Discovery

The official Antigravity documentation lists `<workspace-root>/.agents/skills/<skill-folder>/` as the workspace location for the CLI, turns each skill into a slash command, and offers `/skills reload`.

```text
> /skills reload
  └ Reloaded 9 skills (no changes).
```

"No changes" because the skill was already found when `agy` started. Typing `/book` shows the skill as a slash command with its description:

```text
> /book
> /book-loan-change-review  Guide the implementation and rev...
```

Screenshots: `screenshots/2026-12-21_01_local-tests-and-skills-reload.png`, `screenshots/2026-12-21_02_skill-slash-command-discovered.png`.

## Evidence that the instructions were loaded (not only that the file exists)

The first prompt invoked the skill explicitly and asked the agent to list the skill files it had read (mode `plan`, no code). Full transcript: `agent-logs/part3_with_skill_review_and_implementation.txt`.

- It listed `SKILL.md`, `references/lessons-learned.md` and `scripts/persistence_check.py`.
- It classified the rules: "R1 applies … R2 applies when tests are run (Python 3.12). R3 is not relevant (no date, loan, limit, or validation rule changes)."
- It ran the R1 check from the skill before coding: `git grep -n 'Path("' -- src` → `src/services.py:27` (screenshot `…_05_agent-runs-r1-grep-check.png`).
- It checked the branch (`git branch -a`) as required by "Before changing code" step 4.
- It stopped with 6 open questions instead of deciding them ("Review first").

Apart from listing the files, the prompt only said "Follow the skill"; the rule classification, the grep check, the branch check and the stop for questions come from `SKILL.md`.

## Quota

| Moment | Weekly limit remaining |
|---|---|
| Before any prompt | 100.00 % (`screenshots/…_03_quota-100-start.png`) |
| After Part 3 (2 prompts) and baseline run (1 prompt) | 81.04 % (`…_07_quota-81-after-part3-and-baseline.png`) |
| After the with-skill run (2 prompts) | 70.38 % |
