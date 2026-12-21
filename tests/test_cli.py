"""Integration tests for BookLoanCLI and LibraryService."""

from datetime import date
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.cli import BookLoanCLI
from src.main import main
from src.repositories import (
    DATA_DIR_ENV_VAR,
    JsonBookRepository,
    JsonLoanRepository,
    JsonReaderRepository,
)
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
            env_without_data_dir = {
                key: value for key, value in os.environ.items() if key != DATA_DIR_ENV_VAR
            }
            with patch.dict(os.environ, env_without_data_dir, clear=True):
                outputs = self._run_cli(
                    [
                        "1", "978-0-13-235088-4", "Clean Code", "Robert C. Martin", "2008", "complete", "2",
                        "4", "Ana Lopez", "ana@uni.edu", "+34600111222",
                        "6", "R-001", "",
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
            self.assertIn("Active loans: 0 | Overdue loans: 0", joined)
            self.assertIn("Loan registered: L-001 (due 2026-12-10)", joined)
            self.assertIn("L-001 | ISBN: 978-0-13-235088-4 | Reader: R-001", joined)
            self.assertIn("Report exported to data/reports/loan_report.md", joined)
            self.assertIn("Loan returned: L-001 on 2026-12-12", joined)
            self.assertIn("available: 2/2", joined)
            self.assertIn("Goodbye.", joined)

            report_file = Path(self.tmp_dir.name) / "data" / "reports" / "loan_report.md"
            self.assertTrue(report_file.exists())
            self.assertFalse((Path(self.tmp_dir.name) / "reports" / "loan_report.md").exists())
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
        self.assertIn("Invalid option. Please enter a number from 0 to 11.", joined)
        self.assertIn("Error: Publication year must be an integer.", joined)
        self.assertIn("Error: Unknown reader_id: 'R-999'.", joined)
        self.assertEqual(self.service.list_all_books(), [])

    def test_req06_cli_due_soon_alerts_and_reader_summary(self) -> None:
        self.service.register_book("111", "Book One", "Author", 2020, "pocket", 5)
        reader = self.service.register_reader("Ana Lopez", "ana@uni.edu", "+34600111222")

        # L-001: overdue on 2026-12-12
        self.service.register_loan("111", reader.reader_id, "2026-12-01", "2026-12-10", reference_date="2026-12-01")
        # L-002: due in 3 days on 2026-12-12
        self.service.register_loan("111", reader.reader_id, "2026-12-01", "2026-12-15", reference_date="2026-12-01")
        # L-003: due in 0 days on 2026-12-12
        self.service.register_loan("111", reader.reader_id, "2026-12-01", "2026-12-12", reference_date="2026-12-01")
        # L-004: due in 4 days on 2026-12-12
        self.service.register_loan("111", reader.reader_id, "2026-12-01", "2026-12-16", reference_date="2026-12-01")

        # Verify no automatic alert on startup and check option 11 + option 6
        outputs = self._run_cli(
            [
                "6", "R-001", "2026-12-12",
                "11", "2026-12-12",
                "11", "2026-12-01",
                "0",
            ]
        )
        joined = "\n".join(outputs)
        self.assertIn("=== Book Loan Manager (v1.1) ===", joined)
        self.assertIn("11. Due-soon loan alerts", joined)
        self.assertIn("Active loans: 4 | Overdue loans: 1", joined)
        self.assertIn("ALERT: Loans due within 3 days:", joined)
        self.assertIn("L-003 | ISBN: 111 | Reader: R-001 | Loan: 2026-12-01 | Due: 2026-12-12", joined)
        self.assertIn("L-002 | ISBN: 111 | Reader: R-001 | Loan: 2026-12-01 | Due: 2026-12-15", joined)
        self.assertNotIn("L-001 | ISBN: 111", joined)
        self.assertNotIn("L-004 | ISBN: 111", joined)
        self.assertIn("No loans due soon.", joined)

        # Verify no automatic startup alert even when a loan is due today
        today_str = date.today().isoformat()
        reader2 = self.service.register_reader("Luis Gomez", "luis@uni.edu", "+34600111333")
        self.service.register_loan("111", reader2.reader_id, today_str, today_str, reference_date=today_str)
        startup_only = self._run_cli(["0"])
        self.assertNotIn("ALERT:", "\n".join(startup_only))

    def test_main_starts_and_exits_cleanly_using_env_data_dir(self) -> None:
        with tempfile.TemporaryDirectory() as env_dir:
            outputs: list[str] = []
            inputs = iter(["0"])
            with patch.dict(os.environ, {DATA_DIR_ENV_VAR: env_dir}, clear=False):
                exit_code = main(
                    input_fn=lambda _prompt: next(inputs),
                    output_fn=outputs.append,
                )
            self.assertEqual(exit_code, 0)
            self.assertIn("Goodbye.", "\n".join(outputs))
            self.assertTrue((Path(env_dir) / "books.json").exists())

    def test_main_option_10_exports_report_to_env_data_dir(self) -> None:
        with tempfile.TemporaryDirectory() as env_dir:
            outputs: list[str] = []
            inputs = iter(["10", "2026-12-12", "0"])
            with patch.dict(os.environ, {DATA_DIR_ENV_VAR: env_dir}, clear=False):
                exit_code = main(
                    input_fn=lambda _prompt: next(inputs),
                    output_fn=outputs.append,
                )
            expected_report = Path(env_dir) / "reports" / "loan_report.md"
            self.assertEqual(exit_code, 0)
            self.assertIn(f"Report exported to {expected_report.as_posix()}", "\n".join(outputs))
            self.assertTrue(expected_report.is_file())
            self.assertIn("Reference date: 2026-12-12", expected_report.read_text(encoding="utf-8"))

    def test_main_aborts_safely_on_corrupted_json(self) -> None:
        with tempfile.TemporaryDirectory() as bad_dir:
            bad_file = Path(bad_dir) / "loans.json"
            bad_file.write_text("{broken json", encoding="utf-8")
            errors: list[str] = []
            exit_code = main(data_dir=bad_dir, error_fn=errors.append)
            self.assertEqual(exit_code, 1)
            self.assertTrue(any("Malformed JSON" in err for err in errors))
            self.assertEqual(bad_file.read_text(encoding="utf-8"), "{broken json")


if __name__ == "__main__":
    unittest.main()
