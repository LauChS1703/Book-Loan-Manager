"""Unit tests for LibraryService business rules (AC-01 to AC-04)."""

from pathlib import Path
import tempfile
import unittest

from src.repositories import JsonBookRepository, JsonLoanRepository, JsonReaderRepository
from src.services import LibraryService


class TestLibraryService(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.tmp_dir.name)
        self.book_repo = JsonBookRepository(self.data_dir)
        self.reader_repo = JsonReaderRepository(self.data_dir)
        self.loan_repo = JsonLoanRepository(self.data_dir)
        self.service = LibraryService(self.book_repo, self.reader_repo, self.loan_repo)

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_ac01_valid_registration_and_loan(self) -> None:
        book = self.service.register_book(
            isbn="978-0-13-235088-4",
            title="Clean Code",
            author="Robert C. Martin",
            publication_year=2008,
            edition="Complete",
            total_copies=2,
        )
        reader = self.service.register_reader(
            full_name="Ana Lopez",
            email="ana@uni.edu",
            phone="+34600111222",
        )
        loan = self.service.register_loan(
            isbn=book.isbn,
            reader_id=reader.reader_id,
            loan_date="2026-12-01",
            due_date="2026-12-15",
            reference_date="2026-12-01",
        )
        self.assertEqual(reader.reader_id, "R-001")
        self.assertEqual(loan.loan_id, "L-001")
        updated_book = self.book_repo.get_by_isbn(book.isbn)
        self.assertIsNotNone(updated_book)
        self.assertEqual(updated_book.available_copies, 1)  # type: ignore[union-attr]

    def test_ac02_valid_return_and_duplicate_return_rejection(self) -> None:
        self.service.register_book("978-0-13-235088-4", "Clean Code", "Robert C. Martin", 2008, "pocket", 2)
        reader = self.service.register_reader("Ana Lopez", "ana@uni.edu", "+34600111222")
        loan = self.service.register_loan(
            "978-0-13-235088-4",
            reader.reader_id,
            "2026-12-01",
            "2026-12-15",
            reference_date="2026-12-01",
        )

        returned = self.service.return_book(loan.loan_id, "2026-12-10")
        self.assertEqual(returned.return_date, "2026-12-10")
        self.assertEqual(self.book_repo.get_by_isbn("978-0-13-235088-4").available_copies, 2)  # type: ignore[union-attr]

        with self.assertRaises(ValueError):
            self.service.return_book(loan.loan_id, "2026-12-11")
        self.assertEqual(self.book_repo.get_by_isbn("978-0-13-235088-4").available_copies, 2)  # type: ignore[union-attr]

    def test_ac03_unknown_entity_and_unavailable_book_rejection(self) -> None:
        self.service.register_book("111", "Book One", "Author", 2020, "pocket", 1)
        reader = self.service.register_reader("Ana Lopez", "ana@uni.edu", "+34600111222")

        with self.assertRaises(ValueError):
            self.service.register_loan("111", "R-999", "2026-12-01", "2026-12-15", reference_date="2026-12-01")
        with self.assertRaises(ValueError):
            self.service.register_loan("000", reader.reader_id, "2026-12-01", "2026-12-15", reference_date="2026-12-01")

        self.service.register_loan("111", reader.reader_id, "2026-12-01", "2026-12-15", reference_date="2026-12-01")
        reader2 = self.service.register_reader("Luis Gomez", "luis@uni.edu", "+34600111333")
        with self.assertRaises(ValueError):
            self.service.register_loan("111", reader2.reader_id, "2026-12-02", "2026-12-16", reference_date="2026-12-02")

    def test_ac04_max_active_loans_and_overdue_restriction(self) -> None:
        reader = self.service.register_reader("Ana Lopez", "ana@uni.edu", "+34600111222")
        for idx in range(1, 6):
            self.service.register_book(f"ISBN-{idx}", f"Book {idx}", "Author", 2020, "pocket", 1)

        for idx in range(1, 5):
            self.service.register_loan(
                f"ISBN-{idx}",
                reader.reader_id,
                "2026-12-01",
                "2026-12-10",
                reference_date="2026-12-01",
            )

        with self.assertRaises(ValueError):
            self.service.register_loan(
                "ISBN-5",
                reader.reader_id,
                "2026-12-02",
                "2026-12-12",
                reference_date="2026-12-02",
            )

        # Return 3 loans so reader has 1 active loan left, which is overdue on 2026-12-12
        self.service.return_book("L-002", "2026-12-05")
        self.service.return_book("L-003", "2026-12-05")
        self.service.return_book("L-004", "2026-12-05")

        with self.assertRaises(ValueError):
            self.service.register_loan(
                "ISBN-5",
                reader.reader_id,
                "2026-12-12",
                "2026-12-20",
                reference_date="2026-12-12",
            )

        # Returning the overdue loan unblocks borrowing
        self.service.return_book("L-001", "2026-12-12")
        new_loan = self.service.register_loan(
            "ISBN-5",
            reader.reader_id,
            "2026-12-12",
            "2026-12-20",
            reference_date="2026-12-12",
        )
        self.assertEqual(new_loan.loan_id, "L-005")

    def test_duplicate_isbn_and_email_rejected_without_modifying_files(self) -> None:
        self.service.register_book("111", "Book One", "Author", 2020, "pocket", 1)
        self.service.register_reader("Ana", "ana@uni.edu", "+34600111222")
        books_before = (self.data_dir / "books.json").read_text(encoding="utf-8")
        readers_before = (self.data_dir / "readers.json").read_text(encoding="utf-8")

        with self.assertRaises(ValueError):
            self.service.register_book("111", "Duplicate", "Author", 2020, "pocket", 1)
        with self.assertRaises(ValueError):
            self.service.register_reader("Ana 2", "ANA@uni.edu", "+34600999888")

        self.assertEqual((self.data_dir / "books.json").read_text(encoding="utf-8"), books_before)
        self.assertEqual((self.data_dir / "readers.json").read_text(encoding="utf-8"), readers_before)

    def test_listings_and_get_reader(self) -> None:
        self.service.register_book("111", "Available", "Author", 2020, "pocket", 1)
        self.service.register_book("222", "Checked Out", "Author", 2021, "special", 1)
        reader = self.service.register_reader("Ana", "ana@uni.edu", "+34600111222")
        self.service.register_loan("222", reader.reader_id, "2026-12-01", "2026-12-10", reference_date="2026-12-01")

        self.assertEqual([b.isbn for b in self.service.list_all_books()], ["111", "222"])
        self.assertEqual([b.isbn for b in self.service.list_available_books()], ["111"])
        self.assertEqual([r.reader_id for r in self.service.list_all_readers()], ["R-001"])
        self.assertEqual(self.service.get_reader("R-001"), reader)
        with self.assertRaises(ValueError):
            self.service.get_reader("R-999")

        self.assertEqual(self.service.list_overdue_loans(reference_date="2026-12-10"), [])
        overdue = self.service.list_overdue_loans(reference_date="2026-12-12")
        self.assertEqual([loan.loan_id for loan in overdue], ["L-001"])

    def test_ac05_export_markdown_report_with_statuses_and_contact_details(self) -> None:
        self.service.register_book("978-0-13-235088-4", "Clean Code", "Robert C. Martin", 2008, "complete", 3)
        reader = self.service.register_reader("Ana Lopez", "ana@uni.edu", "+34600111222")

        # L-001: Overdue on 2026-12-12
        self.service.register_loan("978-0-13-235088-4", reader.reader_id, "2026-12-01", "2026-12-10", reference_date="2026-12-01")
        # L-002: Active on 2026-12-12
        self.service.register_loan("978-0-13-235088-4", reader.reader_id, "2026-12-05", "2026-12-15", reference_date="2026-12-05")
        # L-003: Returned
        self.service.register_loan("978-0-13-235088-4", reader.reader_id, "2026-12-01", "2026-12-10", reference_date="2026-12-01")
        self.service.return_book("L-003", "2026-12-08")

        report_path = Path(self.tmp_dir.name) / "reports" / "loan_report.md"
        written_path = self.service.export_loan_report(
            reference_date="2026-12-12",
            output_path=report_path,
        )
        self.assertEqual(written_path, report_path)
        content = report_path.read_text(encoding="utf-8")

        self.assertIn("# Loan Report", content)
        self.assertIn("Reference date: 2026-12-12", content)
        self.assertIn("| L-001 | Clean Code | 978-0-13-235088-4 | Ana Lopez | R-001 | ana@uni.edu | +34600111222 | 2026-12-01 | 2026-12-10 | - | Overdue |", content)
        self.assertIn("| L-002 | Clean Code | 978-0-13-235088-4 | Ana Lopez | R-001 | ana@uni.edu | +34600111222 | 2026-12-05 | 2026-12-15 | - | Active |", content)
        self.assertIn("| L-003 | Clean Code | 978-0-13-235088-4 | Ana Lopez | R-001 | ana@uni.edu | +34600111222 | 2026-12-01 | 2026-12-10 | 2026-12-08 | Returned |", content)
        self.assertNotIn("Due Soon", content)

    def test_export_markdown_report_when_empty(self) -> None:
        report_path = Path(self.tmp_dir.name) / "empty_report.md"
        self.service.export_loan_report(reference_date="2026-12-12", output_path=report_path)
        content = report_path.read_text(encoding="utf-8")
        self.assertIn("Reference date: 2026-12-12", content)
        self.assertIn("No loans recorded.", content)


if __name__ == "__main__":
    unittest.main()
