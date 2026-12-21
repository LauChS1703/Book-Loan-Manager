"""Docker persistence check for Book Loan Manager (used by the book-loan-change-review skill).

Run it in two separate containers that share one volume:

    phase "write"  (container A): creates a book, a reader and a loan, exports the report
    phase "verify" (container B): checks that all of them are still in the data directory

It only uses the public LibraryService API and the BOOK_LOAN_DATA_DIR variable,
so it needs no change to the application. Exit code 0 = all checks passed.
"""

from __future__ import annotations

import sys
from pathlib import Path

# The script is mounted outside /app, so make the application package importable
# from the current working directory (WORKDIR /app in the container).
sys.path.insert(0, str(Path.cwd()))

from src.repositories import (  # noqa: E402
    JsonBookRepository,
    JsonLoanRepository,
    JsonReaderRepository,
    resolve_data_dir,
)
from src.services import LibraryService  # noqa: E402

ISBN = "978-0-13-235088-4"
EMAIL = "persistence.check@uni.edu"
REFERENCE_DATE = "2026-12-12"


def build_service(data_dir: Path) -> LibraryService:
    return LibraryService(
        JsonBookRepository(data_dir),
        JsonReaderRepository(data_dir),
        JsonLoanRepository(data_dir),
    )


def expected_report_path(data_dir: Path) -> Path:
    """Where the report must be after the fix: inside the persistent data directory."""
    return data_dir / "reports" / "loan_report.md"


def write(data_dir: Path) -> int:
    service = build_service(data_dir)
    book = service.register_book(ISBN, "Clean Code", "Robert C. Martin", 2008, "pocket", 2)
    reader = service.register_reader("Ana Lopez", EMAIL, "+34600111222")
    loan = service.register_loan(book.isbn, reader.reader_id, "2026-12-01", "2026-12-15", REFERENCE_DATE)
    report = service.export_loan_report(reference_date=REFERENCE_DATE)
    print(f"WRITE data_dir={data_dir.resolve()}")
    print(f"WRITE book={book.isbn} reader={reader.reader_id} loan={loan.loan_id}")
    print(f"WRITE report={Path(report).resolve()}")
    return 0


def verify(data_dir: Path) -> int:
    service = build_service(data_dir)
    report = expected_report_path(data_dir)
    checks = {
        "book persisted": any(b.isbn == ISBN for b in service.list_all_books()),
        "reader persisted": any(r.email == EMAIL for r in service.list_all_readers()),
        "loan persisted": any(l.isbn == ISBN for l in service.loan_repo.get_all()),
        f"report persisted at {report}": report.is_file(),
    }
    for name, ok in checks.items():
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
    passed = all(checks.values())
    print("RESULT: PASS" if passed else "RESULT: FAIL")
    return 0 if passed else 1


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[1] not in {"write", "verify"}:
        print("usage: python persistence_check.py write|verify", file=sys.stderr)
        return 2
    data_dir = resolve_data_dir()
    return write(data_dir) if argv[1] == "write" else verify(data_dir)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
