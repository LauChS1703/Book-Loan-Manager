"""Business services implementing library catalog, loan, and listing rules."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
import re
from typing import Iterable

from src.models import (
    Book,
    Loan,
    Reader,
    parse_iso_date,
    validate_email,
    validate_non_empty_str,
)
from src.repositories import (
    BookRepository,
    LoanRepository,
    ReaderRepository,
    atomic_write_text,
    resolve_data_dir,
)

MAX_ACTIVE_LOANS = 4


@dataclass(frozen=True)
class ReaderSummary:
    """Summary of a reader's profile and active/overdue loan counts."""

    reader: Reader
    active_loans_count: int
    overdue_loans_count: int


def _escape_markdown_cell(value: str) -> str:
    """Escape pipe characters so table cells remain valid Markdown."""
    return value.replace("|", "\\|")


def _resolve_reference_date(reference_date: str | date | None) -> date:
    """Return explicit reference_date as date, or date.today() when omitted."""
    if reference_date is None:
        return date.today()
    return parse_iso_date(reference_date, "reference_date")


def _next_sequential_id(existing_ids: Iterable[str], prefix: str) -> str:
    """Generate the next sequential ID (e.g., R-001, L-001) from stored IDs."""
    pattern = re.compile(rf"^{re.escape(prefix)}-(\d+)$")
    max_num = 0
    for item_id in existing_ids:
        match = pattern.fullmatch(item_id)
        if match:
            max_num = max(max_num, int(match.group(1)))
    return f"{prefix}-{max_num + 1:03d}"


class LibraryService:
    """Coordinates catalog management, loans, returns, and overdue listings."""

    def __init__(
        self,
        book_repo: BookRepository,
        reader_repo: ReaderRepository,
        loan_repo: LoanRepository,
        data_dir: str | Path | None = None,
    ) -> None:
        self.book_repo = book_repo
        self.reader_repo = reader_repo
        self.loan_repo = loan_repo
        self._data_dir = data_dir

    def register_book(
        self,
        isbn: str,
        title: str,
        author: str,
        publication_year: int,
        edition: str,
        total_copies: int,
    ) -> Book:
        """Validate and register a new book in the catalog."""
        book = Book(
            isbn=isbn,
            title=title,
            author=author,
            publication_year=publication_year,
            edition=edition,
            total_copies=total_copies,
        )
        if self.book_repo.get_by_isbn(book.isbn) is not None:
            raise ValueError(f"A book with ISBN '{book.isbn}' already exists.")
        self.book_repo.add(book)
        return book

    def list_all_books(self) -> list[Book]:
        """Return all registered books."""
        return self.book_repo.get_all()

    def list_available_books(self) -> list[Book]:
        """Return all books with at least one available copy."""
        return [book for book in self.book_repo.get_all() if (book.available_copies or 0) > 0]

    def register_reader(self, full_name: str, email: str, phone: str) -> Reader:
        """Validate and register a new reader with an auto-generated reader_id."""
        normalized_email = validate_email(email)
        if self.reader_repo.get_by_email(normalized_email) is not None:
            raise ValueError(f"A reader with email '{normalized_email}' already exists.")

        existing_ids = (reader.reader_id for reader in self.reader_repo.get_all())
        reader_id = _next_sequential_id(existing_ids, "R")
        reader = Reader(
            reader_id=reader_id,
            full_name=full_name,
            email=normalized_email,
            phone=phone,
        )
        self.reader_repo.add(reader)
        return reader

    def list_all_readers(self) -> list[Reader]:
        """Return all registered readers."""
        return self.reader_repo.get_all()

    def get_reader(self, reader_id: str) -> Reader:
        """Retrieve a single reader by reader_id."""
        cleaned_id = validate_non_empty_str(reader_id, "reader_id")
        reader = self.reader_repo.get_by_id(cleaned_id)
        if reader is None:
            raise ValueError(f"Unknown reader_id: '{cleaned_id}'.")
        return reader

    def get_reader_summary(
        self,
        reader_id: str,
        reference_date: str | date | None = None,
    ) -> ReaderSummary:
        """Return a reader along with their active and overdue loan counts."""
        ref_date = _resolve_reference_date(reference_date)
        reader = self.get_reader(reader_id)
        active_loans = [
            loan
            for loan in self.loan_repo.get_all()
            if loan.reader_id == reader.reader_id and loan.is_active()
        ]
        overdue_count = sum(1 for loan in active_loans if loan.is_overdue(ref_date))
        return ReaderSummary(
            reader=reader,
            active_loans_count=len(active_loans),
            overdue_loans_count=overdue_count,
        )

    def register_loan(
        self,
        isbn: str,
        reader_id: str,
        loan_date: str | date,
        due_date: str | date,
        reference_date: str | date | None = None,
    ) -> Loan:
        """Register a new loan if book and reader pass all business rules."""
        ref_date = _resolve_reference_date(reference_date)
        clean_isbn = validate_non_empty_str(isbn, "isbn")
        clean_reader_id = validate_non_empty_str(reader_id, "reader_id")

        parsed_loan = parse_iso_date(loan_date, "loan_date")
        parsed_due = parse_iso_date(due_date, "due_date")
        if parsed_due < parsed_loan:
            raise ValueError("due_date cannot be earlier than loan_date.")

        book = self.book_repo.get_by_isbn(clean_isbn)
        if book is None:
            raise ValueError(f"Unknown ISBN: '{clean_isbn}'.")

        reader = self.reader_repo.get_by_id(clean_reader_id)
        if reader is None:
            raise ValueError(f"Unknown reader_id: '{clean_reader_id}'.")

        if (book.available_copies or 0) <= 0:
            raise ValueError(f"Book '{book.isbn}' has no available copies.")

        all_loans = self.loan_repo.get_all()
        active_reader_loans = [
            loan for loan in all_loans if loan.reader_id == reader.reader_id and loan.is_active()
        ]
        if len(active_reader_loans) >= MAX_ACTIVE_LOANS:
            raise ValueError(
                f"Reader '{reader.reader_id}' already has the maximum of "
                f"{MAX_ACTIVE_LOANS} active loans."
            )
        if any(loan.is_overdue(ref_date) for loan in active_reader_loans):
            raise ValueError(
                f"Reader '{reader.reader_id}' has at least one overdue loan on {ref_date.isoformat()}."
            )

        loan_id = _next_sequential_id((loan.loan_id for loan in all_loans), "L")
        loan = Loan(
            loan_id=loan_id,
            isbn=book.isbn,
            reader_id=reader.reader_id,
            loan_date=parsed_loan.isoformat(),
            due_date=parsed_due.isoformat(),
        )

        original_available = book.available_copies or 0
        updated_book = Book(
            isbn=book.isbn,
            title=book.title,
            author=book.author,
            publication_year=book.publication_year,
            edition=book.edition,
            total_copies=book.total_copies,
            available_copies=original_available - 1,
        )
        self.book_repo.update(updated_book)
        try:
            self.loan_repo.add(loan)
        except Exception:
            self.book_repo.update(book)
            raise
        return loan

    def return_book(self, loan_id: str, return_date: str | date) -> Loan:
        """Record a book return and restore one available copy."""
        clean_loan_id = validate_non_empty_str(loan_id, "loan_id")
        parsed_return = parse_iso_date(return_date, "return_date")

        loan = self.loan_repo.get_by_id(clean_loan_id)
        if loan is None:
            raise ValueError(f"Unknown loan_id: '{clean_loan_id}'.")
        if loan.return_date is not None:
            raise ValueError(f"Loan '{loan.loan_id}' has already been returned.")

        book = self.book_repo.get_by_isbn(loan.isbn)
        if book is None:
            raise ValueError(f"Book '{loan.isbn}' associated with loan '{loan.loan_id}' not found.")

        current_available = book.available_copies if book.available_copies is not None else 0
        if current_available >= book.total_copies:
            raise ValueError(
                f"Cannot return loan '{loan.loan_id}': all copies of '{book.isbn}' are already available."
            )

        updated_loan = Loan(
            loan_id=loan.loan_id,
            isbn=loan.isbn,
            reader_id=loan.reader_id,
            loan_date=loan.loan_date,
            due_date=loan.due_date,
            return_date=parsed_return.isoformat(),
        )
        updated_book = Book(
            isbn=book.isbn,
            title=book.title,
            author=book.author,
            publication_year=book.publication_year,
            edition=book.edition,
            total_copies=book.total_copies,
            available_copies=current_available + 1,
        )
        self.loan_repo.update(updated_loan)
        try:
            self.book_repo.update(updated_book)
        except Exception:
            self.loan_repo.update(loan)
            raise
        return updated_loan

    def list_overdue_loans(self, reference_date: str | date | None = None) -> list[Loan]:
        """Return all active loans that are overdue as of reference_date."""
        ref_date = _resolve_reference_date(reference_date)
        return [loan for loan in self.loan_repo.get_all() if loan.is_overdue(ref_date)]

    def list_due_soon_loans(self, reference_date: str | date | None = None) -> list[Loan]:
        """Return all active loans due within DUE_SOON_DAYS, sorted by (due_date, loan_id)."""
        ref_date = _resolve_reference_date(reference_date)
        due_soon = [loan for loan in self.loan_repo.get_all() if loan.is_due_soon(ref_date)]
        return sorted(due_soon, key=lambda loan: (loan.due_date, loan.loan_id))

    def export_loan_report(
        self,
        reference_date: str | date | None = None,
        output_path: str | Path | None = None,
    ) -> Path:
        """Export a Markdown report of all loans to <data_dir>/reports/loan_report.md or output_path."""
        ref_date = _resolve_reference_date(reference_date)
        target_path = (
            Path(output_path)
            if output_path is not None
            else resolve_data_dir(self._data_dir) / "reports" / "loan_report.md"
        )

        books_by_isbn = {book.isbn: book for book in self.book_repo.get_all()}
        readers_by_id = {reader.reader_id: reader for reader in self.reader_repo.get_all()}
        loans = sorted(self.loan_repo.get_all(), key=lambda loan: loan.loan_id)

        lines = [
            "# Loan Report",
            "",
            f"Reference date: {ref_date.isoformat()}",
            "",
        ]
        if not loans:
            lines.append("No loans recorded.")
        else:
            lines.extend(
                [
                    "| Loan ID | Book Title | ISBN | Reader Name | Reader ID | Email | Phone | Loan Date | Due Date | Return Date | Status |",
                    "|---|---|---|---|---|---|---|---|---|---|---|",
                ]
            )
            for loan in loans:
                book = books_by_isbn.get(loan.isbn)
                reader = readers_by_id.get(loan.reader_id)
                book_title = book.title if book is not None else "Unknown Book"
                reader_name = reader.full_name if reader is not None else "Unknown Reader"
                reader_email = reader.email if reader is not None else "-"
                reader_phone = reader.phone if reader is not None else "-"
                return_display = loan.return_date if loan.return_date is not None else "-"
                row = [
                    loan.loan_id,
                    book_title,
                    loan.isbn,
                    reader_name,
                    loan.reader_id,
                    reader_email,
                    reader_phone,
                    loan.loan_date,
                    loan.due_date,
                    return_display,
                    loan.status(ref_date),
                ]
                escaped = " | ".join(_escape_markdown_cell(cell) for cell in row)
                lines.append(f"| {escaped} |")

        atomic_write_text(target_path, "\n".join(lines) + "\n")
        return target_path
