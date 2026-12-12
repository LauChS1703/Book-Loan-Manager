# 02 — AC-06: data survives container replacement

- **Date:** 2026-12-12
- **Performed by:** Person 4 (Yousef)
- **Branch / code:** `feature/docker-verification`, created from `develop` after the merge of `feature/core-app` (v1.0)
- **Environment:** Windows, PowerShell, Docker Desktop (`docker:desktop-linux`), image `book-loan-manager` built from the repository `Dockerfile` (`python:3.12-slim`)

## Result: AC-06 PASS

| Step | Expected | Actual | Result |
|---|---|---|---|
| Container `blm1` with volume `book_data:/app/data`: register book, reader, loan | `R-001`, `L-001`, available `1/2` | `R-001`, `L-001`, available `1/2` | PASS |
| `docker rm blm1` + `docker ps -a` | `blm1` no longer exists | `blm1` not listed | PASS |
| New container `blm2` with the same volume: list books | Clean Code, available `1/2` | Clean Code, available `1/2` | PASS |
| `blm2`: list readers | `R-001 Ana López` | `R-001 Ana López` | PASS |
| `blm2`: overdue loans on `2026-12-20` | `L-001` (proves the loan survived) | `L-001` | PASS |

This check goes further than AC-06 requires (book and reader): the loan `L-001` also survived.

## 1. Container 1 (`blm1`): create data

> The numbered menu printed before every `Select an option:` prompt is shown as `[menu]` for readability. It was identical each time. Everything else is copied unchanged from the terminal.

```text
PS C:\Users\YKassem\Book-Loan-Manager> docker volume create book_data
book_data
PS C:\Users\YKassem\Book-Loan-Manager> docker run -it --name blm1 -v book_data:/app/data book-loan-manager

[menu]
Select an option: 1
ISBN: 978-0-13-235088-4
Title: Clean Code
Author: Robert C. Martin
Publication year: 2008
Edition (pocket/special/complete): pocket
Total copies: 2
Book registered: Clean Code (978-0-13-235088-4)

[menu]
Select an option: 4
Full name: Ana López
Email: ana@uni.edu
Phone: +34600111222
Reader registered: R-001 - Ana López

[menu]
Select an option: 7
Book ISBN: 978-0-13-235088-4
Reader ID: R-001
Loan date (YYYY-MM-DD): 2026-12-01
Due date (YYYY-MM-DD): 2026-12-15
Reference date (YYYY-MM-DD, blank for today):
Loan registered: L-001 (due 2026-12-15)

[menu]
Select an option: 3
978-0-13-235088-4 | Clean Code by Robert C. Martin (2008, pocket) | available: 1/2

[menu]
Select an option: 10
Reference date (YYYY-MM-DD, blank for today):
Report exported to reports/loan_report.md

[menu]
Select an option: 0
Goodbye.

```

## 2. Remove container 1

```text
PS C:\Users\YKassem\Book-Loan-Manager> docker rm blm1
blm1
PS C:\Users\YKassem\Book-Loan-Manager> docker ps -a
CONTAINER ID   IMAGE                     COMMAND                  CREATED          STATUS                        PORTS                  NAMES
[5 unrelated containers from other projects (hello-world, my-first-website) omitted — no blm1 in the list]
```

## 3. Container 2 (`blm2`): same volume, new container

```text
PS C:\Users\YKassem\Book-Loan-Manager> docker run -it --name blm2 -v book_data:/app/data book-loan-manager

[menu]
Select an option: 2
978-0-13-235088-4 | Clean Code by Robert C. Martin (2008, pocket) | available: 1/2

[menu]
Select an option: 5
R-001 | Ana López | ana@uni.edu | +34600111222

[menu]
Select an option: 9
Reference date (YYYY-MM-DD, blank for today): 2026-12-20
L-001 | ISBN: 978-0-13-235088-4 | Reader: R-001 | Loan: 2026-12-01 | Due: 2026-12-15

[menu]
Select an option: 0
Goodbye.

```
