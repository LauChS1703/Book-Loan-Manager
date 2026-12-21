# Requirements Specification — Book Loan Manager

## 1. Context, Intended User, and Technical Stack
- **Application Name:** Book Loan Manager
- **Intended User:** A librarian or manager of a small library (university department, classroom, or reading club) who manages books, readers, and loans from a computer.
- **Interface:** Command-Line Interface (CLI) in the terminal with a clear numbered menu for all operations.
- **Language & Dependencies:** Python 3.12 using the **Python Standard Library only** (no third-party packages required, to keep Docker builds simple and reliable).
- **Actual Test Command:** `python -m unittest discover -s tests`

---

## 2. Data Model & Identifiers
1. **Book**
   - `isbn` (string, unique identifier)
   - `title` (string, non-empty)
   - `author` (string, non-empty)
   - `publication_year` (integer)
   - `edition` (string; allowed values: `"pocket"`, `"special"`, `"complete"`)
   - `total_copies` (integer, `>= 1`)
   - `available_copies` (integer, `0 <= available_copies <= total_copies`)

2. **Reader**
   - `reader_id` (string, auto-generated sequentially, e.g., `R-001`, `R-002`; no passwords required)
   - `full_name` (string, non-empty)
   - `email` (string, unique)
   - `phone` (string)

3. **Loan**
   - `loan_id` (string, auto-generated sequentially, e.g., `L-001`, `L-002`)
   - `isbn` (string, references an existing Book)
   - `reader_id` (string, references an existing Reader)
   - `loan_date` (string, `YYYY-MM-DD`)
   - `due_date` (string, `YYYY-MM-DD`, must satisfy `due_date >= loan_date`)
   - `return_date` (string `YYYY-MM-DD` or `null` while the loan is active)

---

## 3. Business Rules & Status Formulas
- **Maximum Active Loans:** A reader may have at most **4 active loans** (`return_date is None`) at the same time (`MAX_ACTIVE_LOANS = 4`).
- **Overdue Restriction:** If a reader has at least **1 overdue loan**, they cannot borrow another book until all overdue loans are returned.
- **Overdue Definition:** A loan is overdue if `return_date is None` and `reference_date > due_date`.
- **Due-Soon Definition (for v1.1 `REQ-06`):** A loan is due soon if `return_date is None` and `0 <= (due_date - reference_date).days <= 3` (`DUE_SOON_DAYS = 3`).
- **Deterministic Reference Date:** All operations that evaluate overdue or due-soon status (listing overdue loans, reader summary, and exporting the loan report) must accept an **optional `reference_date`** (`YYYY-MM-DD`). If omitted, the application defaults to the system's current date (`date.today()`). This ensures unit tests and Docker verification are 100% deterministic.

---

## 4. Numbered Requirements

### Version 1.0 (Initial Release)
- **REQ-01 — Catalog Management:** Register and view books and readers. Auto-generate unique `reader_id` values (`R-001`, etc.) without passwords.
- **REQ-02 — Loans & Returns:** Register a new loan with `loan_date` and `due_date` (decrementing `available_copies` by 1) and record a book return with `return_date` (incrementing `available_copies` by 1).
- **REQ-03 — Listings:** List all available books (`available_copies > 0`) and list all overdue loans for a given `reference_date` (defaulting to today).
- **REQ-04 — Local JSON Persistence:** Store books, readers, and loans in local JSON files (`books.json`, `readers.json`, `loans.json`) inside the data directory.
- **REQ-05 — Markdown Loan Report Export:** Export a loan report to `<BOOK_LOAN_DATA_DIR>/reports/loan_report.md` (defaulting to `data/reports/loan_report.md`, or `/app/data/reports/loan_report.md` in Docker; an explicit `output_path` overrides it) containing each loan's ID, book title/ISBN, reader name/ID, reader contact (`email` and `phone`), `loan_date`, `due_date`, `return_date`, and status (`Active`, `Overdue`, or `Returned`).

### Version 1.1 (Incremental GitFlow Change — Added After v1.0 Release)
- **REQ-06 — Due-Soon Alerts & Reader Overdue Summary:**
  - Display an on-screen alert listing loans that are due within **3 days** (`0 <= (due_date - reference_date).days <= 3`) and include the `Due Soon` status in the exported Markdown report.
  - When consulting a reader, display a quick summary showing their total active loans and how many of them are currently overdue.

---

## 5. Valid and Invalid Inputs (Validation Rules)
Invalid inputs must be **rejected with a clear error message** without modifying stored JSON files:

### Business & Integrity Rejections
- Unknown `reader_id` or unknown `isbn` when registering a loan or querying a reader.
- Duplicate `isbn` when registering a new book, or duplicate `email` when registering a new reader.
- Borrowing a book with `available_copies == 0`.
- Borrowing when the reader already has `4` active loans.
- Borrowing when the reader has at least `1` overdue loan on the given `reference_date`.
- Duplicate return: attempting to return a `loan_id` that already has a `return_date` set, or returning a book when `available_copies == total_copies`.
- `due_date < loan_date` or `return_date < loan_date`.

### Format Rejections
- **Dates (`loan_date`, `due_date`, `return_date`, `reference_date`):** Must strictly match `YYYY-MM-DD` and represent a valid calendar date (reject `2026-02-30`, `09/12/2026`, or empty strings).
- **Publication Year:** Must be an integer between `1450` and the current year (reject text, negative numbers, or future years).
- **Email:** Must contain no spaces, exactly one `@`, and at least one `.` in the domain part (e.g., `user@example.com`).
- **Phone:** Must contain between `7` and `15` digits (optional leading `+`), rejecting letters or shorter numbers.
- **Edition:** Must be one of `"pocket"`, `"special"`, or `"complete"` (case-insensitive normalization allowed, reject any other value).
- **Total Copies:** Must be an integer `>= 1`.

---

## 6. Persistence & Docker Readiness
- Data is stored in JSON files inside a configurable data directory controlled by the optional environment variable **`BOOK_LOAN_DATA_DIR`**, defaulting to `data/` if not set.
- **First Run / Empty Directory:** If the data directory or JSON files (`books.json`, `readers.json`, `loans.json`) do not exist on startup, the application must create them automatically as empty collections (`[]`) without crashing.
- **Corrupted JSON:** If an existing JSON file is malformed, the application must display a clear error message and exit/abort safely without overwriting the file.
- **Container Replacement:** When running in Docker with a mounted volume (e.g., `-v book_data:/app/data`), all registered books, readers, and loans must survive container removal and replacement.

---

## 7. Acceptance Examples
- **AC-01 (Valid Registration & Loan):** Register book `978-0-13-235088-4` (*Clean Code*, `total_copies=2`) and reader *Ana López* (`ana@uni.edu`, `+34600111222` -> `R-001`). Register loan on `2026-12-01` with `due_date=2026-12-15` -> creates `L-001` and reduces `available_copies` to `1`.
- **AC-02 (Valid Return & Duplicate Return Rejection):** Return `L-001` on `2026-12-10` -> `available_copies` returns to `2`. Attempting to return `L-001` a second time is rejected with an error message, and `available_copies` remains `2`.
- **AC-03 (Unknown Entity & Unavailable Book Rejection):** Attempting a loan for unknown reader `R-999` or unknown ISBN `000` is rejected. Borrowing a book with `available_copies == 0` is rejected.
- **AC-04 (Format & Limit Validation):** Reject `publication_year=2099`, `email="invalid"`, `phone="123"`, or `due_date="2026-02-30"`. Reject a 5th active loan for a reader who already has 4 active loans, and reject a new loan if the reader has an overdue loan.
- **AC-05 (Deterministic Overdue Check & Markdown Export):** Given an active loan with `due_date=2026-12-10`, checking overdue loans with `reference_date=2026-12-12` lists it as overdue, and exporting the report writes `<BOOK_LOAN_DATA_DIR>/reports/loan_report.md` (default `data/reports/loan_report.md`) with reader contact details and `Overdue` status.
- **AC-06 (Docker Persistence):** Start the Docker container with a mounted data volume, add a book and a reader, stop and remove the container, start a new container with the same volume, and verify the book and reader are still present.

---

## 8. Scope Exclusions (Out of Scope)
- User authentication, passwords, or role-based login screens.
- Graphical User Interface (GUI), mobile app, or web server.
- Real email, SMS, or push notifications.
- Monetary fines, fees, or payment processing.
- External databases (SQL/NoSQL servers).
- PDF generation from inside the application.
