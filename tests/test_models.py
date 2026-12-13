"""Unit tests for domain models and format validations."""

from datetime import date
import unittest

from src.models import Book, Loan, Reader


class TestBookModel(unittest.TestCase):
    def test_valid_book_defaults_available_copies(self) -> None:
        book = Book(
            isbn="978-0-13-235088-4",
            title="Clean Code",
            author="Robert C. Martin",
            publication_year=2008,
            edition="Complete",
            total_copies=2,
        )
        self.assertEqual(book.edition, "complete")
        self.assertEqual(book.available_copies, 2)

    def test_rejects_invalid_publication_year(self) -> None:
        for bad_year in (1449, 2099, -5, "2020", True):
            with self.subTest(bad_year=bad_year):
                with self.assertRaises(ValueError):
                    Book(
                        isbn="123",
                        title="Test",
                        author="Author",
                        publication_year=bad_year,  # type: ignore[arg-type]
                        edition="pocket",
                        total_copies=1,
                    )

    def test_rejects_invalid_edition(self) -> None:
        with self.assertRaises(ValueError):
            Book(
                isbn="123",
                title="Test",
                author="Author",
                publication_year=2020,
                edition="hardcover",
                total_copies=1,
            )

    def test_rejects_invalid_copies(self) -> None:
        with self.assertRaises(ValueError):
            Book("123", "Test", "Author", 2020, "pocket", total_copies=0)
        with self.assertRaises(ValueError):
            Book("123", "Test", "Author", 2020, "pocket", total_copies=2, available_copies=3)
        with self.assertRaises(ValueError):
            Book("123", "Test", "Author", 2020, "pocket", total_copies=2, available_copies=-1)

    def test_roundtrip_dict(self) -> None:
        book = Book("123", "Test", "Author", 2020, "special", total_copies=3, available_copies=1)
        restored = Book.from_dict(book.to_dict())
        self.assertEqual(restored, book)


class TestReaderModel(unittest.TestCase):
    def test_valid_reader_normalizes_email(self) -> None:
        reader = Reader(
            reader_id="R-001",
            full_name="Ana Lopez",
            email="Ana@Uni.EDU",
            phone="+34600111222",
        )
        self.assertEqual(reader.email, "ana@uni.edu")
        self.assertEqual(reader.phone, "+34600111222")

    def test_rejects_invalid_email(self) -> None:
        for bad_email in ("invalid", "a b@uni.edu", "@uni.edu", "ana@uni", "ana@uni..edu"):
            with self.subTest(bad_email=bad_email):
                with self.assertRaises(ValueError):
                    Reader("R-001", "Ana", bad_email, "+34600111222")

    def test_rejects_invalid_phone(self) -> None:
        for bad_phone in ("123", "abc12345", "+34 600 111 222", "1234567890123456"):
            with self.subTest(bad_phone=bad_phone):
                with self.assertRaises(ValueError):
                    Reader("R-001", "Ana", "ana@uni.edu", bad_phone)


class TestLoanModel(unittest.TestCase):
    def test_valid_loan_and_statuses(self) -> None:
        loan = Loan(
            loan_id="L-001",
            isbn="978-0-13-235088-4",
            reader_id="R-001",
            loan_date="2026-12-01",
            due_date="2026-12-10",
        )
        self.assertTrue(loan.is_active())
        # 4 days before due_date -> Active (not due soon, not overdue)
        self.assertFalse(loan.is_overdue(date(2026, 12, 6)))
        self.assertFalse(loan.is_due_soon(date(2026, 12, 6)))
        self.assertEqual(loan.status(date(2026, 12, 6)), "Active")

        # 3 days before due_date (upper limit) -> Due Soon
        self.assertFalse(loan.is_overdue(date(2026, 12, 7)))
        self.assertTrue(loan.is_due_soon(date(2026, 12, 7)))
        self.assertEqual(loan.status(date(2026, 12, 7)), "Due Soon")

        # 0 days before due_date (lower limit) -> Due Soon
        self.assertFalse(loan.is_overdue(date(2026, 12, 10)))
        self.assertTrue(loan.is_due_soon(date(2026, 12, 10)))
        self.assertEqual(loan.status(date(2026, 12, 10)), "Due Soon")

        # Past due_date -> Overdue takes precedence over Due Soon
        self.assertTrue(loan.is_overdue(date(2026, 12, 12)))
        self.assertFalse(loan.is_due_soon(date(2026, 12, 12)))
        self.assertEqual(loan.status(date(2026, 12, 12)), "Overdue")

        returned = Loan(
            loan_id="L-001",
            isbn="978-0-13-235088-4",
            reader_id="R-001",
            loan_date="2026-12-01",
            due_date="2026-12-10",
            return_date="2026-12-12",
        )
        self.assertFalse(returned.is_active())
        self.assertFalse(returned.is_overdue(date(2026, 12, 20)))
        self.assertFalse(returned.is_due_soon(date(2026, 12, 10)))
        self.assertEqual(returned.status(date(2026, 12, 10)), "Returned")
        self.assertEqual(returned.status(date(2026, 12, 20)), "Returned")

    def test_rejects_invalid_dates_and_ordering(self) -> None:
        for bad_date in ("2026-02-30", "09/12/2026", "", "2026-12-1"):
            with self.subTest(bad_date=bad_date):
                with self.assertRaises(ValueError):
                    Loan("L-001", "123", "R-001", "2026-12-01", bad_date)

        with self.assertRaises(ValueError):
            Loan("L-001", "123", "R-001", "2026-12-10", "2026-12-05")

        with self.assertRaises(ValueError):
            Loan("L-001", "123", "R-001", "2026-12-10", "2026-12-15", return_date="2026-12-09")


if __name__ == "__main__":
    unittest.main()
