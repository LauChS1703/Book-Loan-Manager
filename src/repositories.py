"""Repository protocols and atomic JSON file persistence."""

from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile
from typing import Any, Callable, Generic, Protocol, TypeVar

from src.models import Book, Loan, Reader

DATA_DIR_ENV_VAR = "BOOK_LOAN_DATA_DIR"
DEFAULT_DATA_DIR = "data"

T = TypeVar("T")


class RepositoryError(Exception):
    """Raised when persistence storage cannot be read or written safely."""


def resolve_data_dir(data_dir: str | Path | None = None) -> Path:
    """Resolve the data directory from an explicit argument or BOOK_LOAN_DATA_DIR."""
    if data_dir is not None:
        return Path(data_dir)
    env_dir = os.environ.get(DATA_DIR_ENV_VAR, "").strip()
    return Path(env_dir) if env_dir else Path(DEFAULT_DATA_DIR)


def atomic_write_text(target_path: Path, content: str) -> None:
    """Write text to a temporary file in the same directory and replace atomically."""
    target_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=target_path.parent,
            prefix=".tmp_",
            suffix=".tmp",
            delete=False,
        ) as handle:
            tmp_path = Path(handle.name)
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, target_path)
    except OSError as exc:
        if tmp_path is not None and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise RepositoryError(f"Failed to write {target_path}: {exc}") from exc


class BookRepository(Protocol):
    """Storage interface for Book entities."""

    def get_all(self) -> list[Book]: ...

    def get_by_isbn(self, isbn: str) -> Book | None: ...

    def add(self, book: Book) -> None: ...

    def update(self, book: Book) -> None: ...


class ReaderRepository(Protocol):
    """Storage interface for Reader entities."""

    def get_all(self) -> list[Reader]: ...

    def get_by_id(self, reader_id: str) -> Reader | None: ...

    def get_by_email(self, email: str) -> Reader | None: ...

    def add(self, reader: Reader) -> None: ...


class LoanRepository(Protocol):
    """Storage interface for Loan entities."""

    def get_all(self) -> list[Loan]: ...

    def get_by_id(self, loan_id: str) -> Loan | None: ...

    def add(self, loan: Loan) -> None: ...

    def update(self, loan: Loan) -> None: ...


class _JsonCollectionStore(Generic[T]):
    """Shared JSON array storage helper with eager validation and atomic writes."""

    def __init__(
        self,
        file_path: Path,
        from_dict: Callable[[Any], T],
        to_dict: Callable[[T], dict[str, Any]],
        key_fn: Callable[[T], str],
    ) -> None:
        self.file_path = file_path
        self._from_dict = from_dict
        self._to_dict = to_dict
        self._key_fn = key_fn
        self._initialize_storage()

    def _initialize_storage(self) -> None:
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.file_path.exists():
            atomic_write_text(self.file_path, "[]\n")
            return
        # Validate existing file on startup without overwriting malformed data.
        self.load_all()

    def load_all(self) -> list[T]:
        try:
            raw_text = self.file_path.read_text(encoding="utf-8")
        except OSError as exc:
            raise RepositoryError(f"Cannot read {self.file_path}: {exc}") from exc

        try:
            raw_data = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            raise RepositoryError(
                f"Malformed JSON in {self.file_path}: {exc.msg} (line {exc.lineno})."
            ) from exc

        if not isinstance(raw_data, list):
            raise RepositoryError(
                f"Malformed JSON in {self.file_path}: expected a JSON list."
            )

        items: list[T] = []
        for idx, entry in enumerate(raw_data):
            try:
                items.append(self._from_dict(entry))
            except ValueError as exc:
                raise RepositoryError(
                    f"Invalid record at index {idx} in {self.file_path}: {exc}"
                ) from exc
        return items

    def _save_all(self, items: list[T]) -> None:
        payload = json.dumps(
            [self._to_dict(item) for item in items],
            indent=2,
            ensure_ascii=False,
        )
        atomic_write_text(self.file_path, f"{payload}\n")

    def add(self, item: T) -> None:
        items = self.load_all()
        key = self._key_fn(item)
        if any(self._key_fn(existing) == key for existing in items):
            raise RepositoryError(f"Duplicate key '{key}' in {self.file_path.name}.")
        items.append(item)
        self._save_all(items)

    def update(self, item: T) -> None:
        items = self.load_all()
        key = self._key_fn(item)
        for index, existing in enumerate(items):
            if self._key_fn(existing) == key:
                items[index] = item
                self._save_all(items)
                return
        raise RepositoryError(f"Record '{key}' not found in {self.file_path.name}.")


class JsonBookRepository:
    """JSON file repository for Book entities (books.json)."""

    def __init__(self, data_dir: str | Path | None = None) -> None:
        resolved = resolve_data_dir(data_dir)
        self._store = _JsonCollectionStore(
            file_path=resolved / "books.json",
            from_dict=Book.from_dict,
            to_dict=Book.to_dict,
            key_fn=lambda book: book.isbn,
        )

    def get_all(self) -> list[Book]:
        return self._store.load_all()

    def get_by_isbn(self, isbn: str) -> Book | None:
        return next((book for book in self.get_all() if book.isbn == isbn), None)

    def add(self, book: Book) -> None:
        self._store.add(book)

    def update(self, book: Book) -> None:
        self._store.update(book)


class JsonReaderRepository:
    """JSON file repository for Reader entities (readers.json)."""

    def __init__(self, data_dir: str | Path | None = None) -> None:
        resolved = resolve_data_dir(data_dir)
        self._store = _JsonCollectionStore(
            file_path=resolved / "readers.json",
            from_dict=Reader.from_dict,
            to_dict=Reader.to_dict,
            key_fn=lambda reader: reader.reader_id,
        )

    def get_all(self) -> list[Reader]:
        return self._store.load_all()

    def get_by_id(self, reader_id: str) -> Reader | None:
        return next(
            (reader for reader in self.get_all() if reader.reader_id == reader_id),
            None,
        )

    def get_by_email(self, email: str) -> Reader | None:
        normalized = email.strip().lower()
        return next(
            (reader for reader in self.get_all() if reader.email.lower() == normalized),
            None,
        )

    def add(self, reader: Reader) -> None:
        self._store.add(reader)


class JsonLoanRepository:
    """JSON file repository for Loan entities (loans.json)."""

    def __init__(self, data_dir: str | Path | None = None) -> None:
        resolved = resolve_data_dir(data_dir)
        self._store = _JsonCollectionStore(
            file_path=resolved / "loans.json",
            from_dict=Loan.from_dict,
            to_dict=Loan.to_dict,
            key_fn=lambda loan: loan.loan_id,
        )

    def get_all(self) -> list[Loan]:
        return self._store.load_all()

    def get_by_id(self, loan_id: str) -> Loan | None:
        return next((loan for loan in self.get_all() if loan.loan_id == loan_id), None)

    def add(self, loan: Loan) -> None:
        self._store.add(loan)

    def update(self, loan: Loan) -> None:
        self._store.update(loan)
