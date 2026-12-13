"""Console CLI for Book Loan Manager."""

from __future__ import annotations

from typing import Callable

from src.models import Book, Loan
from src.repositories import RepositoryError
from src.services import LibraryService

MENU_TEXT = """
=== Book Loan Manager (v1.1) ===
1. Register book
2. List all books
3. List available books
4. Register reader
5. List all readers
6. View reader by ID
7. Register loan
8. Return book
9. List overdue loans
10. Export Markdown loan report
11. Due-soon loan alerts
0. Exit
""".strip()


class BookLoanCLI:
    """Interactive numbered-menu console interface."""

    def __init__(
        self,
        service: LibraryService,
        input_fn: Callable[[str], str] = input,
        output_fn: Callable[[str], None] = print,
    ) -> None:
        self.service = service
        self._input = input_fn
        self._output = output_fn
        self._actions: dict[str, Callable[[], None]] = {
            "1": self._register_book,
            "2": self._list_all_books,
            "3": self._list_available_books,
            "4": self._register_reader,
            "5": self._list_all_readers,
            "6": self._view_reader,
            "7": self._register_loan,
            "8": self._return_book,
            "9": self._list_overdue_loans,
            "10": self._export_loan_report,
            "11": self._list_due_soon_loans,
        }

    def run(self) -> None:
        """Run the main CLI menu loop until exit or EOF."""
        while True:
            self._output("")
            self._output(MENU_TEXT)
            try:
                choice = self._input("Select an option: ").strip()
            except (EOFError, KeyboardInterrupt):
                self._output("\nGoodbye.")
                return

            if choice == "0":
                self._output("Goodbye.")
                return

            action = self._actions.get(choice)
            if action is None:
                self._output("Invalid option. Please enter a number from 0 to 11.")
                continue

            try:
                action()
            except (EOFError, KeyboardInterrupt):
                self._output("\nOperation cancelled. Goodbye.")
                return
            except (ValueError, RepositoryError) as exc:
                self._output(f"Error: {exc}")

    def _prompt(self, label: str) -> str:
        return self._input(f"{label}: ").strip()

    def _prompt_int(self, label: str) -> int:
        raw = self._prompt(label)
        try:
            return int(raw)
        except ValueError as exc:
            raise ValueError(f"{label} must be an integer.") from exc

    def _prompt_optional_date(self, label: str = "Reference date (YYYY-MM-DD, blank for today)") -> str | None:
        raw = self._prompt(label)
        return raw if raw else None

    def _print_books(self, books: list[Book], empty_message: str) -> None:
        if not books:
            self._output(empty_message)
            return
        for book in books:
            self._output(
                f"{book.isbn} | {book.title} by {book.author} ({book.publication_year}, "
                f"{book.edition}) | available: {book.available_copies}/{book.total_copies}"
            )

    def _print_loans(
        self,
        loans: list[Loan],
        empty_message: str,
        header: str | None = None,
    ) -> None:
        if not loans:
            self._output(empty_message)
            return
        if header is not None:
            self._output(header)
        for loan in loans:
            self._output(
                f"{loan.loan_id} | ISBN: {loan.isbn} | Reader: {loan.reader_id} | "
                f"Loan: {loan.loan_date} | Due: {loan.due_date}"
            )

    def _register_book(self) -> None:
        isbn = self._prompt("ISBN")
        title = self._prompt("Title")
        author = self._prompt("Author")
        year = self._prompt_int("Publication year")
        edition = self._prompt("Edition (pocket/special/complete)")
        total_copies = self._prompt_int("Total copies")
        book = self.service.register_book(isbn, title, author, year, edition, total_copies)
        self._output(f"Book registered: {book.title} ({book.isbn})")

    def _list_all_books(self) -> None:
        self._print_books(self.service.list_all_books(), "No books registered.")

    def _list_available_books(self) -> None:
        self._print_books(self.service.list_available_books(), "No available books.")

    def _register_reader(self) -> None:
        full_name = self._prompt("Full name")
        email = self._prompt("Email")
        phone = self._prompt("Phone")
        reader = self.service.register_reader(full_name, email, phone)
        self._output(f"Reader registered: {reader.reader_id} - {reader.full_name}")

    def _list_all_readers(self) -> None:
        readers = self.service.list_all_readers()
        if not readers:
            self._output("No readers registered.")
            return
        for reader in readers:
            self._output(
                f"{reader.reader_id} | {reader.full_name} | {reader.email} | {reader.phone}"
            )

    def _view_reader(self) -> None:
        reader_id = self._prompt("Reader ID")
        reader = self.service.get_reader(reader_id)
        reference_date = self._prompt_optional_date()
        summary = self.service.get_reader_summary(reader.reader_id, reference_date=reference_date)
        self._output(
            f"{summary.reader.reader_id} | {summary.reader.full_name} | "
            f"{summary.reader.email} | {summary.reader.phone}"
        )
        self._output(
            f"Active loans: {summary.active_loans_count} | "
            f"Overdue loans: {summary.overdue_loans_count}"
        )

    def _register_loan(self) -> None:
        isbn = self._prompt("Book ISBN")
        reader_id = self._prompt("Reader ID")
        loan_date = self._prompt("Loan date (YYYY-MM-DD)")
        due_date = self._prompt("Due date (YYYY-MM-DD)")
        reference_date = self._prompt_optional_date()
        loan = self.service.register_loan(isbn, reader_id, loan_date, due_date, reference_date)
        self._output(f"Loan registered: {loan.loan_id} (due {loan.due_date})")

    def _return_book(self) -> None:
        loan_id = self._prompt("Loan ID")
        return_date = self._prompt("Return date (YYYY-MM-DD)")
        loan = self.service.return_book(loan_id, return_date)
        self._output(f"Loan returned: {loan.loan_id} on {loan.return_date}")

    def _list_overdue_loans(self) -> None:
        reference_date = self._prompt_optional_date()
        overdue = self.service.list_overdue_loans(reference_date)
        self._print_loans(overdue, "No overdue loans.")

    def _list_due_soon_loans(self) -> None:
        reference_date = self._prompt_optional_date()
        due_soon = self.service.list_due_soon_loans(reference_date)
        self._print_loans(
            due_soon,
            "No loans due soon.",
            header="ALERT: Loans due within 3 days:",
        )

    def _export_loan_report(self) -> None:
        reference_date = self._prompt_optional_date()
        output_path = self.service.export_loan_report(reference_date=reference_date)
        self._output(f"Report exported to {output_path.as_posix()}")
