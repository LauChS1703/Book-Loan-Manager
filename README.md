# Book Loan Manager

A lightweight Python CLI application for managing books, readers, loans and returns in a small library.

The application provides a numbered terminal menu, local JSON persistence and Markdown loan report generation.

## 1. Project Overview

**Book Loan Manager** is designed for librarians and managers of small libraries, university departments, classrooms or reading clubs.

Its purpose is to simplify book catalog management, reader registration and loan tracking through a simple command-line interface.

## 2. Features

### Version 1.0 — Initial Release

- **Book Management:** Register and list books.
- **Reader Management:** Register readers with automatically generated IDs.
- **Loan Management:** Register loans and process book returns.
- **Availability Tracking:** Automatically update available book copies.
- **Loan Restrictions:** Enforce maximum active loans and overdue restrictions.
- **Overdue Tracking:** List overdue loans using a configurable reference date.
- **JSON Persistence:** Store books, readers and loans locally.
- **Markdown Reports:** Export loan reports containing book, reader, contact and loan information.

### Version 1.1 — Incremental Update

- **Due-Soon Alerts (`REQ-06`):** Identify active loans due within the next three days (`0 <= (due_date - reference_date).days <= 3`) from menu option `11. Due-soon loan alerts` with an optional reference date.
- **Reader Summary (`REQ-06`):** When consulting a reader via option `6. View reader by ID` (with an optional reference date), display their active loan count and overdue loan count.
- **Enhanced Reports (`REQ-06`):** Include the `Due Soon` status in exported Markdown reports.

## 3. Technical Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Interface | Command-Line Interface (CLI) |
| Dependencies | Python Standard Library |
| Persistence | JSON files |
| Testing | Python unittest |
| Containerization | Docker |
| Documentation | Markdown |
| Version Control | Git and GitHub |

No third-party Python packages are required.

## 4. Project Architecture

The application follows a modular architecture:

| Module | Responsibility |
|---|---|
| `main.py` | Application initialization and execution |
| `models.py` | Book, Reader and Loan data models |
| `repositories.py` | JSON persistence and data access |
| `services.py` | Business logic and validation |
| `cli.py` | Terminal menus and user interaction |

The architecture follows relevant SOLID principles and uses lightweight design patterns to maintain separation of responsibilities and testability.

## 5. Data Persistence

Application data is stored in three JSON files:

```text
data/
├── books.json
├── readers.json
├── loans.json
└── reports/
    └── loan_report.md
```

The data directory can be configured through the `BOOK_LOAN_DATA_DIR` environment variable.

By default, the application uses `data/`.

Exported Markdown loan reports are stored in `<BOOK_LOAN_DATA_DIR>/reports/loan_report.md` (defaulting to `data/reports/loan_report.md`) so they live alongside the JSON files.

Missing directories and JSON files are automatically initialized with empty collections.

Malformed existing JSON files must produce a clear error without overwriting existing data.

## 6. Business Rules

The application enforces the following restrictions:

- A reader can have a maximum of **4 active loans**.
- Readers with overdue loans cannot borrow additional books.
- Books cannot be borrowed when no copies are available.
- Duplicate ISBNs and reader email addresses are rejected.
- Returned loans cannot be returned again.
- Loan dates and return dates must satisfy the specified date validation rules.
- Invalid operations must not modify stored JSON data.

### Date-based statuses

Status precedence for a loan evaluated at `reference_date` (defaulting to today):

- **Returned:** The loan has a recorded return date.
- **Overdue:** An active loan has passed its due date (`reference_date > due_date`).
- **Due Soon:** An active loan is due within the next three days (`0 <= (due_date - reference_date).days <= 3`, v1.1).
- **Active:** An active loan with more than three days remaining until its due date.

Date calculations support an optional reference date to ensure deterministic testing.

## 7. Project Documentation

- [`requirements.md`](requirements.md) — Complete functional and technical requirements.
- [`implementation-plan.md`](implementation-plan.md) — Architecture, module responsibilities, SOLID principles and development plan.
- [`TEAM_GUIDE.md`](TEAM_GUIDE.md) — Team responsibilities and GitFlow workflow (available in `develop`).

## 8. Running and Testing Locally

Run the interactive CLI application from the repository root:

```bash
python -m src.main
```

The CLI (`v1.1`) provides a numbered menu (`0`–`11`):

1. Register book
2. List all books
3. List available books
4. Register reader
5. List all readers
6. View reader by ID *(prompts for an optional reference date and shows active and overdue loan counts)*
7. Register loan
8. Return book
9. List overdue loans *(optional reference date)*
10. Export Markdown loan report *(optional reference date)*
11. Due-soon loan alerts *(optional reference date)*
0. Exit

Optionally, configure a custom JSON data directory:

```bash
# Linux / macOS
BOOK_LOAN_DATA_DIR=/path/to/data python -m src.main
```

```powershell
# Windows PowerShell
$env:BOOK_LOAN_DATA_DIR="path/to/data"; python -m src.main
```

The project uses Python's built-in `unittest` framework. Run the complete test suite from the repository root with:

```bash
python -m unittest discover -s tests
```

Tests cover:

- Data validation.
- Book and reader registration.
- Loan registration and returns.
- Loan restrictions.
- JSON persistence.
- Overdue calculations (and due-soon calculations in v1.1).
- Markdown report generation.
- CLI and entry point integration.

## 9. Docker

Build the Docker image from the repository root:

```bash
docker build -t book-loan-manager .
```

Run the interactive CLI application inside Docker with a persistent data volume mounted at `/app/data` (`BOOK_LOAN_DATA_DIR=/app/data`). Both the JSON files and the exported report (`/app/data/reports/loan_report.md`) are stored inside this volume and survive container replacement:

```bash
docker run -it --rm -v book_data:/app/data book-loan-manager
```

Run the complete test suite inside Docker:

```bash
docker run --rm book-loan-manager python -m unittest discover -s tests
```

## 10. Development Workflow

The team follows GitFlow:

- `main`: Stable releases.
- `develop`: Integration branch.
- `feature/*`: New functionality.
- `hotfix/*`: Corrections to released defects.

The initial release is tagged `v1.0`.

The REQ-06 implementation is developed separately on a feature branch and included in the subsequent `v1.1` release.

AI-assisted code generation is performed using Antigravity CLI (`agy`), with independent code review and testing.

## 11. Project Goals

The project aims to demonstrate:

- Requirements specification and software planning.
- AI-assisted software development.
- Modular architecture and SOLID principles.
- Automated testing and validation.
- Docker packaging and persistent storage.
- GitFlow collaboration and version management.
- Critical evaluation of AI-generated code.

---

**Book Loan Manager**  
*Professional Skills for Engineers (HPI) — Unit 3.6*
