# 04 — v1.1 tests inside Docker and agent quota usage

- **Date:** 2026-12-13
- **Performed by:** Person 3
- **Environment:** Windows 11, Docker Desktop (`docker:desktop-linux`), branch `feature/due-soon-alerts` at `95236e0`

## Docker build

```text
> docker build -t book-loan-manager:v1.1 .
[+] Building 13.3s (11/11) FINISHED                         docker:desktop-linux
 => [internal] load metadata for docker.io/library/python:3.12-slim          2.5s
 => [1/5] FROM docker.io/library/python:3.12-slim@sha256:5b5fe805d367...      9.6s
 => [2/5] WORKDIR /app                                                       0.3s
 => [3/5] COPY src/ ./src/                                                   0.0s
 => [4/5] COPY tests/ ./tests/                                               0.0s
 => [5/5] RUN mkdir -p /app/data /app/reports                                0.2s
 => exporting to image                                                       0.4s
 => => naming to docker.io/library/book-loan-manager:v1.1                    0.0s
```

## Tests inside the container (Python 3.12)

```text
> docker run --rm book-loan-manager:v1.1 python -m unittest discover -s tests
...............................
----------------------------------------------------------------------
Ran 31 tests in 0.513s

OK
```

## Antigravity CLI quota (free plan)

| Moment | `agy usage` output |
|---|---|
| 2026-12-08, before any prompt | `Gemini Models  Weekly Limit Remaining  100%  2026-12-15 22:19 GMT` |
| 2026-12-13, after 4 prompts (2 for v1.0, 2 for v1.1) | `Gemini Models  Weekly Limit Remaining  39%  2026-12-19 12:53 GMT` |

**Observations (system limits):**

- The 4 prompts used about **61%** of the weekly quota of one personal account; most of it went to the two implementation prompts.
- The reset date moved from 2026-12-15 22:19 to 2026-12-19 12:53, which suggests the weekly window starts at the first real use (2026-12-12 12:53), not at sign-in.
- With this quota one account could not have afforded many correction cycles; asking for an ambiguity review before each implementation prompt helped keep the number of prompts low.
