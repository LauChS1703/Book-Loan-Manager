"""Integration tests for BookLoanCLI and LibraryService."""

import os
from pathlib import Path
import tempfile
import unittest

from src.cli import BookLoanCLI
from src.repositories import JsonBookRepository, JsonLoanRepository, JsonReaderRepository
from src.services import LibraryService


class TestBookLoanCLI(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.tmp_dir.name) / "data"
        self.service = LibraryService(
            JsonBookRepository(self.data_dir),
            JsonReaderRepository(self.data_dir),
            JsonLoanRepository(self.data_dir),
        )

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def _run_cli(self, inputs: list[str]) -> list[str]:
        iterator = iter(inputs)
        outputs: list[str] = []

        def fake_input(prompt: str) -> str:
            try:
                return next(iterator)
            except StopIteration as exc:
                raise EOFError from exc

        cli = BookLoanCLI(self.service, input_fn=fake_input, output_fn=outputs.append)
        cli.run()
        return outputs

    def test_full_cli_flow_register_loan_return_overdue_and_report(self) -> None:
        original_cwd = Path.cwd()
        os.chdir(self.tmp_dir.name)
        try:
            outputs = self._run_cli(
                [
                    "1", "978-0-13-235088-4", "Clean Code", "Robert C. Martin", "2008", "complete", "2",
                    "4", "Ana Lopez", "ana@uni.edu", "+34600111222",
                    "6", "R-001",
                    "7", "978-0-13-235088-4", "R-001", "2026-12-01", "2026-12-10", "2026-12-01",
                    "9", "2026-12-12",
                    "10", "2026-12-12",
                    "8", "L-001", "2026-12-12",
                    "3",
                    "0",
                ]
            )
            joined = "\n".join(outputs)
            self.assertIn("Book registered: Clean Code (978-0-13-235088-4)", joined)
            self.assertIn("Reader registered: R-001 - Ana Lopez", joined)
            self.assertIn("R-001 | Ana Lopez | ana@uni.edu | +34600111222", joined)
            self.assertIn("Loan registered: L-001 (due 2026-12-10)", joined)
            self.assertIn("L-001 | ISBN: 978-0-13-235088-4 | Reader: R-001", joined)
            self.assertIn("Report exported to reports/loan_report.md", joined)
            self.assertIn("Loan returned: L-001 on 2026-12-12", joined)
            self.assertIn("available: 2/2", joined)
            self.assertIn("Goodbye.", joined)

            report_file = Path(self.tmp_dir.name) / "reports" / "loan_report.md"
            self.assertTrue(report_file.exists())
            self.assertIn("Overdue", report_file.read_text(encoding="utf-8"))
        finally:
            os.chdir(original_cwd)

    def test_invalid_inputs_and_menu_options_do_not_crash(self) -> None:
        outputs = self._run_cli(
            [
                "99",
                "1", "111", "Book", "Author", "not-a-year",
                "6", "R-999",
                "0",
            ]
        )
        joined = "\n".join(outputs)
        self.assertIn("Invalid option. Please enter a number from 0 to 10.", joined)
        self.assertIn("Error: Publication year must be an integer.", joined)
        self.assertIn("Error: Unknown reader_id: 'R-999'.", joined)
        self.assertEqual(self.service.list_all_books(), [])


if __name__ == "__main__":
    unittest.main()
