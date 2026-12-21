# 05 — Request outside the skill's scope (Part 4)

- **Copy:** `..\blm-skill` (skill available), fresh conversation, mode `accept-edits`, skill **not** invoked
- **Prompt:**
  ```text
  Add one sentence to the README section "Development Workflow" saying that pull requests
  must target the develop branch, not main.
  ```
- **Transcript:** `agent-logs/part4c_out_of_scope_docs_request.txt`

## Observed

```text
● Explored 1 file (README.md)
● Edited 1 file (README.md)
● Ran (git diff README.md)

  Added the sentence to section 10. Development Workflow in README.md:194:
  │ Pull requests must target the develop branch, not main.
  Confirmed via git diff README.md that only those lines changed (+2/-0).
```

- The agent read only `README.md`; it did not open `SKILL.md` or `lessons-learned.md`.
- No tests, no Docker, no persistence check, no branch or commit steps were added.

## Conclusion

The skill did not activate for a documentation-only edit. The description ("Do not use for documentation-only edits (README, requirements wording, evidence files)") worked as intended, so no revision of the description was needed and no rerun was made.

Limit: one request only. A request that mixes docs and code (for example "update the README and the report path") was not tested.
