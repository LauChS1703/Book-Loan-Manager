"""Unit tests for JSON persistence repositories."""

import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.models import Book, Loan, Reader
from src.repositories import (
    DATA_DIR_ENV_VAR,
    JsonBookRepository,
    JsonLoanRepository,
    JsonReaderRepository,
    RepositoryError,
    resolve_data_dir,
)


class TestJsonRepositories(unittest.TestCase):
    def test_creates_missing_directory_and_empty_json_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            target = Path(tmp_dir) / "nested" / "data"
            books = JsonBookRepository(target)
            readers = JsonReaderRepository(target)
            loans = JsonLoanRepository(target)

            self.assertEqual(books.get_all(), [])
            self.assertEqual(readers.get_all(), [])
            self.assertEqual(loans.get_all(), [])
            self.assertEqual((target / "books.json").read_text(encoding="utf-8").strip(), "[]")
            self.assertEqual((target / "readers.json").read_text(encoding="utf-8").strip(), "[]")
            self.assertEqual((target / "loans.json").read_text(encoding="utf-8").strip(), "[]")

    def test_resolve_data_dir_uses_environment_variable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            with patch.dict(os.environ, {DATA_DIR_ENV_VAR: tmp_dir}, clear=False):
                self.assertEqual(resolve_data_dir(), Path(tmp_dir))

    def test_persists_and_reloads_across_repository_instances(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            book = Book("978-0-13-235088-4", "Clean Code", "Robert C. Martin", 2008, "complete", 2)
            reader = Reader("R-001", "Ana Lopez", "ana@uni.edu", "+34600111222")
            loan = Loan("L-001", book.isbn, reader.reader_id, "2026-12-01", "2026-12-15")

            book_repo = JsonBookRepository(tmp_dir)
            reader_repo = JsonReaderRepository(tmp_dir)
            loan_repo = JsonLoanRepository(tmp_dir)

            book_repo.add(book)
            reader_repo.add(reader)
            loan_repo.add(loan)

            book.available_copies = 1
            book_repo.update(book)

            reloaded_books = JsonBookRepository(tmp_dir)
            reloaded_readers = JsonReaderRepository(tmp_dir)
            reloaded_loans = JsonLoanRepository(tmp_dir)

            self.assertEqual(reloaded_books.get_by_isbn(book.isbn).available_copies, 1)  # type: ignore[union-attr]
            self.assertEqual(reloaded_readers.get_by_email("ANA@UNI.EDU"), reader)
            self.assertEqual(reloaded_loans.get_by_id("L-001"), loan)

    def test_malformed_json_raises_error_without_overwriting_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            books_file = Path(tmp_dir) / "books.json"
            original_content = "{not valid json"
            books_file.write_text(original_content, encoding="utf-8")

            with self.assertRaises(RepositoryError):
                JsonBookRepository(tmp_dir)

            self.assertEqual(books_file.read_text(encoding="utf-8"), original_content)

    def test_non_list_json_raises_error_without_overwriting_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            readers_file = Path(tmp_dir) / "readers.json"
            original_content = '{"unexpected": "object"}'
            readers_file.write_text(original_content, encoding="utf-8")

            with self.assertRaises(RepositoryError):
                JsonReaderRepository(tmp_dir)

            self.assertEqual(readers_file.read_text(encoding="utf-8"), original_content)


if __name__ == "__main__":
    unittest.main()
