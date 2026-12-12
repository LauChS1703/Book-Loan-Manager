# 04 — Acceptance checks AC-01 to AC-05 inside Docker

- **Date:** 2026-12-12
- **Performed by:** Person 4 (Yousef)
- **Branch / code:** `feature/docker-verification`, created from `develop` after the merge of `feature/core-app` (v1.0)
- **Environment:** Windows, PowerShell, Docker Desktop (`docker:desktop-linux`), image `book-loan-manager` built from the repository `Dockerfile` (`python:3.12-slim`)
- **Container:** `blm3`, same volume `book_data` as in `02` (continues with `R-001`, `L-001` from AC-06)

## Result

| AC | Input in the CLI (Docker) | Expected | Actual output | Result |
|---|---|---|---|---|
| AC-01 | Book 978-0-13-235088-4 (2 copies), Ana López, loan 2026-12-01 → 2026-12-15 | `R-001`, `L-001`, available 1/2 | `R-001`, `L-001`, `available: 1/2` (see `02`, container `blm1`) | PASS |
| AC-02 | Return `L-001` on 2026-12-10 | available 2/2 | `Loan returned: L-001 on 2026-12-10`, `available: 2/2` | PASS |
| AC-02 | Return `L-001` again on 2026-12-11 | Rejected, copies stay 2/2 | `Error: Loan 'L-001' has already been returned.`, `available: 2/2` | PASS |
| AC-03 | Loan for unknown reader `R-999` | Rejected | `Error: Unknown reader_id: 'R-999'.` | PASS |
| AC-03 | Loan for unknown ISBN `000` | Rejected | `Error: Unknown ISBN: '000'.` | PASS |
| AC-03 | Book `111` with 1 copy lent to R-001 (`L-002`), then R-002 tries to borrow it | Rejected | `Error: Book '111' has no available copies.` | PASS |
| AC-04 | `publication_year=2099` | Rejected | `Error: publication_year must be between 1450 and 2026.` | PASS |
| AC-04 | `email="invalid"` | Rejected | `Error: email must contain exactly one '@'.` | PASS |
| AC-04 | `phone="123"` | Rejected | `Error: phone must contain between 7 and 15 digits with an optional leading '+'.` | PASS |
| AC-04 | `due_date="2026-02-30"` | Rejected | `Error: due_date is not a valid calendar date: 2026-02-30.` | PASS |
| AC-04 | 5th active loan for R-001 (`L-002`–`L-005` active) | Rejected | `Error: Reader 'R-001' already has the maximum of 4 active loans.` | PASS |
| AC-04 | New loan for R-002 with overdue `L-006` (due 2026-12-05) | Rejected | `Error: Reader 'R-002' has at least one overdue loan on 2026-12-12.` | PASS |
| AC-05 | Overdue loans on 2026-12-12 | `L-006` | `L-006 \| ISBN: 333 \| Reader: R-002 ...` | PASS |
| AC-05 | Export report with reference date 2026-12-12 | Contact details, statuses Returned / Active / Overdue | `L-001 Returned`, `L-002`–`L-005 Active`, `L-006 Overdue`, email and phone present | PASS |

The final report also shows that no rejected operation created data: there is no `L-007`, R-002 has only `L-006`, and no reader "Test" was created.

## Observations (not failures)

- **Loan created already overdue:** `L-006` (loan 2026-12-01, due 2026-12-05) was accepted on 2026-12-12, although it is overdue at the moment it is created. `requirements.md` only requires `due_date >= loan_date`, so this is allowed by our specification. It is a gap in the spec, not an agent error. (We used it on purpose to test the overdue rule.)
- **Validation only after all prompts:** when registering a book with year 2099, the CLI still asks for edition and copies and only then shows the error and returns to the menu. Correct behaviour, but the user has to type everything again.

## Full terminal log

> The numbered menu printed before every `Select an option:` prompt is shown as `[menu]` for readability. It was identical each time. Everything else is copied unchanged from the terminal.

```text
PS C:\Users\YKassem\Book-Loan-Manager> docker run -it --name blm3 -v book_data:/app/data book-loan-manager

[menu]
Select an option: 8
Loan ID: L-001
Return date (YYYY-MM-DD): 2026-12-10
Loan returned: L-001 on 2026-12-10

[menu]
Select an option: 3
978-0-13-235088-4 | Clean Code by Robert C. Martin (2008, pocket) | available: 2/2

[menu]
Select an option: 8
Loan ID: L-001
Return date (YYYY-MM-DD): 2026-12-11
Error: Loan 'L-001' has already been returned.

[menu]
Select an option: 3
978-0-13-235088-4 | Clean Code by Robert C. Martin (2008, pocket) | available: 2/2

[menu]
Select an option: 7
Book ISBN: 978-0-13-235088-4
Reader ID: R-999
Loan date (YYYY-MM-DD): 2026-12-01
Due date (YYYY-MM-DD): 2026-12-15
Reference date (YYYY-MM-DD, blank for today):
Error: Unknown reader_id: 'R-999'.

[menu]
Select an option: 7
Book ISBN: 000
Reader ID: R-001
Loan date (YYYY-MM-DD): 2026-12-01
Due date (YYYY-MM-DD): 2026-12-15
Reference date (YYYY-MM-DD, blank for today):
Error: Unknown ISBN: '000'.

[menu]
Select an option: 1
ISBN: 111
Title: Test Book
Author: Tester
Publication year: 2020
Edition (pocket/special/complete): pocket
Total copies: 1
Book registered: Test Book (111)

[menu]
Select an option: 7
Book ISBN: 111
Reader ID: R-001
Loan date (YYYY-MM-DD): 2026-12-01
Due date (YYYY-MM-DD): 2026-12-15
Reference date (YYYY-MM-DD, blank for today):
Loan registered: L-002 (due 2026-12-15)

[menu]
Select an option: 4
Full name: Ben Ruiz
Email: ben@uni.edu
Phone: +34600222333
Reader registered: R-002 - Ben Ruiz

[menu]
Select an option: 7
Book ISBN: 111
Reader ID: R-002
Loan date (YYYY-MM-DD): 2026-12-01
Due date (YYYY-MM-DD): 2026-12-15
Reference date (YYYY-MM-DD, blank for today):
Error: Book '111' has no available copies.

[menu]
Select an option: 1
ISBN: 222
Title: X
Author: Y
Publication year: 2099
Edition (pocket/special/complete): pocket
Total copies: 1
Error: publication_year must be between 1450 and 2026.

[menu]
Select an option: 4
Full name: Test
Email: invalid
Phone: +34600333444
Error: email must contain exactly one '@'.

[menu]
Select an option: 4
Full name: Test
Email: t@uni.edu
Phone: 123
Error: phone must contain between 7 and 15 digits with an optional leading '+'.

[menu]
Select an option: 7
Book ISBN: 978-0-13-235088-4
Reader ID: R-001
Loan date (YYYY-MM-DD): 2026-12-01
Due date (YYYY-MM-DD): 2026-02-30
Reference date (YYYY-MM-DD, blank for today):
Error: due_date is not a valid calendar date: 2026-02-30.

[menu]
Select an option: 1
ISBN: 333
Title: Refactoring
Author: Martin Fowler
Publication year: 2018
Edition (pocket/special/complete): special
Total copies: 5
Book registered: Refactoring (333)

[menu]
Select an option: 7
Book ISBN: 333
Reader ID: R-001
Loan date (YYYY-MM-DD): 2026-12-01
Due date (YYYY-MM-DD): 2026-12-15
Reference date (YYYY-MM-DD, blank for today):
Loan registered: L-003 (due 2026-12-15)

[menu]
Select an option: 7
Book ISBN: 333
Reader ID: R-001
Loan date (YYYY-MM-DD): 2026-12-01
Due date (YYYY-MM-DD): 2026-12-15
Reference date (YYYY-MM-DD, blank for today):
Loan registered: L-004 (due 2026-12-15)

[menu]
Select an option: 7
Book ISBN: 333
Reader ID: R-001
Loan date (YYYY-MM-DD): 2026-12-01
Due date (YYYY-MM-DD): 2026-12-15
Reference date (YYYY-MM-DD, blank for today):
Loan registered: L-005 (due 2026-12-15)

[menu]
Select an option: 7
Book ISBN: 333
Reader ID: R-001
Loan date (YYYY-MM-DD): 2026-12-01
Due date (YYYY-MM-DD): 2026-12-15
Reference date (YYYY-MM-DD, blank for today):
Error: Reader 'R-001' already has the maximum of 4 active loans.

[menu]
Select an option: 7
Book ISBN: 333
Reader ID: R-002
Loan date (YYYY-MM-DD): 2026-12-01
Due date (YYYY-MM-DD): 2026-12-05
Reference date (YYYY-MM-DD, blank for today):
Loan registered: L-006 (due 2026-12-05)

[menu]
Select an option: 7
Book ISBN: 333
Reader ID: R-002
Loan date (YYYY-MM-DD): 2026-12-12
Due date (YYYY-MM-DD): 2026-12-20
Reference date (YYYY-MM-DD, blank for today):
Error: Reader 'R-002' has at least one overdue loan on 2026-12-12.

[menu]
Select an option: 9
Reference date (YYYY-MM-DD, blank for today): 2026-12-12
L-006 | ISBN: 333 | Reader: R-002 | Loan: 2026-12-01 | Due: 2026-12-05

[menu]
Select an option: 10
Reference date (YYYY-MM-DD, blank for today): 2026-12-12
Report exported to reports/loan_report.md

[menu]
Select an option: 0
Goodbye.
PS C:\Users\YKassem\Book-Loan-Manager> docker cp blm3:/app/reports/loan_report.md .\loan_report_ac05.md
Successfully copied 944B (transferred 2.56kB) to C:\Users\YKassem\Book-Loan-Manager\loan_report_ac05.md
PS C:\Users\YKassem\Book-Loan-Manager> Get-Content .\loan_report_ac05.md -Encoding UTF8
# Loan Report

Reference date: 2026-12-12

| Loan ID | Book Title | ISBN | Reader Name | Reader ID | Email | Phone | Loan Date | Due Date | Return Date | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| L-001 | Clean Code | 978-0-13-235088-4 | Ana López | R-001 | ana@uni.edu | +34600111222 | 2026-12-01 | 2026-12-15 | 2026-12-10 | Returned |
| L-002 | Test Book | 111 | Ana López | R-001 | ana@uni.edu | +34600111222 | 2026-12-01 | 2026-12-15 | - | Active |
| L-003 | Refactoring | 333 | Ana López | R-001 | ana@uni.edu | +34600111222 | 2026-12-01 | 2026-12-15 | - | Active |
| L-004 | Refactoring | 333 | Ana López | R-001 | ana@uni.edu | +34600111222 | 2026-12-01 | 2026-12-15 | - | Active |
| L-005 | Refactoring | 333 | Ana López | R-001 | ana@uni.edu | +34600111222 | 2026-12-01 | 2026-12-15 | - | Active |
| L-006 | Refactoring | 333 | Ben Ruiz | R-002 | ben@uni.edu | +34600222333 | 2026-12-01 | 2026-12-05 | - | Overdue |
PS C:\Users\YKassem\Book-Loan-Manager> docker rm blm3
blm3
PS C:\Users\YKassem\Book-Loan-Manager>

```

The report shown at the end is saved as `2026-12-12_06_loan-report-ac05.md`.
