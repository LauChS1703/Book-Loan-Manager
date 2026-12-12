# 03 — Finding: the Markdown report is lost when the container is replaced

- **Date:** 2026-12-12
- **Performed by:** Person 4 (Yousef)
- **Branch / code:** `feature/docker-verification`, created from `develop` after the merge of `feature/core-app` (v1.0)
- **Environment:** Windows, PowerShell, Docker Desktop (`docker:desktop-linux`), image `book-loan-manager` built from the repository `Dockerfile` (`python:3.12-slim`)

## Request

`requirements.md` REQ-05 asks for the report in `reports/loan_report.md` (or a configurable path) and §6 asks that data survive container replacement with a mounted volume (`-v book_data:/app/data`).

## Result

The app writes the report to `/app/reports/loan_report.md` (relative path `reports/` from `WORKDIR /app`, `DEFAULT_REPORT_PATH` in `src/services.py`). `/app/reports` is **not** inside the mounted volume `/app/data`. The report exists only inside the container that created it.

## Evidence

1. In container `blm1` option 10 printed `Report exported to reports/loan_report.md` (see `02`).
2. Before removing `blm1`, the file was copied out of the stopped container. It existed and was correct:

```text
PS C:\Users\YKassem\Book-Loan-Manager> docker cp blm1:/app/reports/loan_report.md .\loan_report_from_blm1.md
PS C:\Users\YKassem\Book-Loan-Manager> type .\loan_report_from_blm1.md
# Loan Report

Reference date: 2026-12-12

| Loan ID | Book Title | ISBN | Reader Name | Reader ID | Email | Phone | Loan Date | Due Date | Return Date | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| L-001 | Clean Code | 978-0-13-235088-4 | Ana LÃ³pez | R-001 | ana@uni.edu | +34600111222 | 2026-12-01 | 2026-12-15 | - | Active |
```

   Saved as `2026-12-12_05_loan-report-from-container-1.md`.

3. After `docker rm blm1`, with the same volume in a new container, `/app/reports` is empty:

```text
PS C:\Users\YKassem\Book-Loan-Manager> docker run --rm -v book_data:/app/data book-loan-manager ls -la /app/reports
total 8
drwxr-xr-x 2 root root 4096 Dec 12 14:35 .
drwxr-xr-x 1 root root 4096 Dec 12 14:35 ..
```

Books, readers and loans survived (see `02`), the report did not.

## Likely cause

Unclear input, not a model limitation: our `requirements.md` puts the data directory under `BOOK_LOAN_DATA_DIR` but the report under a separate `reports/` folder, and the plan's Docker strategy only mentions a volume for data. The agent followed this literally (`RUN mkdir -p /app/data /app/reports`, volume only on `/app/data`). Person 3 had already noted this limitation in `03-agent-v1.0/2026-12-12_03_independent-verification.md` (finding 4); this file confirms it in Docker.

## Possible corrections (to be decided by the team, not applied here)

- Write the report inside the data directory (e.g. `$BOOK_LOAN_DATA_DIR/reports/loan_report.md`), or
- add a configurable report path (e.g. `BOOK_LOAN_REPORTS_DIR`) and mount a second volume, or
- document in the README that the report must be copied out with `docker cp <container>:/app/reports/loan_report.md .` before removing the container (only works without `--rm`).

## Side note (not a defect)

`Ana LÃ³pez` in step 2 is a display problem of Windows PowerShell 5 `type`, which reads the file with the wrong encoding. The app writes UTF-8 (`encoding="utf-8"` in `atomic_write_text`, `src/repositories.py`). Reading the AC-05 report with `Get-Content ... -Encoding UTF8` shows `Ana López` correctly (see `04`).
