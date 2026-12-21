"""Application entry point for Book Loan Manager."""

from __future__ import annotations

from pathlib import Path
import sys
from typing import Callable

from src.cli import BookLoanCLI
from src.repositories import (
    JsonBookRepository,
    JsonLoanRepository,
    JsonReaderRepository,
    RepositoryError,
    resolve_data_dir,
)
from src.services import LibraryService


def main(
    data_dir: str | Path | None = None,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
    error_fn: Callable[[str], None] | None = None,
) -> int:
    """Initialize persistence, services, and CLI; return process exit code."""
    report_error = error_fn if error_fn is not None else (lambda msg: print(msg, file=sys.stderr))
    resolved_dir = resolve_data_dir(data_dir)
    try:
        book_repo = JsonBookRepository(resolved_dir)
        reader_repo = JsonReaderRepository(resolved_dir)
        loan_repo = JsonLoanRepository(resolved_dir)
    except RepositoryError as exc:
        report_error(f"Error: {exc}")
        return 1

    service = LibraryService(book_repo, reader_repo, loan_repo, data_dir=resolved_dir)
    cli = BookLoanCLI(service, input_fn=input_fn, output_fn=output_fn)
    cli.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
