"""Domain models and format validation for Book Loan Manager."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
import re
from typing import Any

ALLOWED_EDITIONS = ("pocket", "special", "complete")
MIN_PUBLICATION_YEAR = 1450
DUE_SOON_DAYS = 3
_ISO_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_PHONE_PATTERN = re.compile(r"^\+?\d{7,15}$")


def validate_non_empty_str(value: Any, field_name: str) -> str:
    """Ensure a value is a non-empty string after trimming whitespace."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string.")
    return value.strip()


def validate_int(value: Any, field_name: str) -> int:
    """Ensure a value is a genuine integer (rejecting booleans and non-ints)."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{field_name} must be an integer.")
    return value


def parse_iso_date(value: Any, field_name: str) -> date:
    """Parse a strict YYYY-MM-DD date string (or date) into a date object."""
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a date string in YYYY-MM-DD format.")
    cleaned = value.strip()
    if not _ISO_DATE_PATTERN.fullmatch(cleaned):
        raise ValueError(f"{field_name} must strictly match YYYY-MM-DD.")
    try:
        return date.fromisoformat(cleaned)
    except ValueError as exc:
        raise ValueError(f"{field_name} is not a valid calendar date: {cleaned}.") from exc


def format_iso_date(value: Any, field_name: str) -> str:
    """Validate a date value and return its YYYY-MM-DD string representation."""
    return parse_iso_date(value, field_name).isoformat()


def validate_publication_year(value: Any) -> int:
    """Validate that publication_year is an integer between 1450 and the current year."""
    year = validate_int(value, "publication_year")
    current_year = date.today().year
    if year < MIN_PUBLICATION_YEAR or year > current_year:
        raise ValueError(
            f"publication_year must be between {MIN_PUBLICATION_YEAR} and {current_year}."
        )
    return year


def validate_edition(value: Any) -> str:
    """Normalize and validate book edition against allowed values."""
    cleaned = validate_non_empty_str(value, "edition").lower()
    if cleaned not in ALLOWED_EDITIONS:
        allowed = ", ".join(ALLOWED_EDITIONS)
        raise ValueError(f"edition must be one of: {allowed}.")
    return cleaned


def validate_email(value: Any) -> str:
    """Validate email format (no spaces, single '@', dot in domain)."""
    if not isinstance(value, str):
        raise ValueError("email must be a string.")
    cleaned = value.strip().lower()
    if not cleaned or any(ch.isspace() for ch in cleaned):
        raise ValueError("email must not be empty or contain spaces.")
    if cleaned.count("@") != 1:
        raise ValueError("email must contain exactly one '@'.")
    local, domain = cleaned.split("@")
    if not local or not domain or "." not in domain:
        raise ValueError("email must include a valid local part and domain with '.'.")
    if any(part == "" for part in domain.split(".")):
        raise ValueError("email domain contains an empty label.")
    return cleaned


def validate_phone(value: Any) -> str:
    """Validate phone number: optional leading '+' followed by 7 to 15 digits."""
    if not isinstance(value, str):
        raise ValueError("phone must be a string.")
    cleaned = value.strip()
    if not _PHONE_PATTERN.fullmatch(cleaned):
        raise ValueError(
            "phone must contain between 7 and 15 digits with an optional leading '+'."
        )
    return cleaned


def _require_mapping(data: Any, model_name: str) -> dict[str, Any]:
    """Verify that deserialized JSON data for a model is a dictionary."""
    if not isinstance(data, dict):
        raise ValueError(f"Invalid {model_name} record: expected an object.")
    return data


def _require_keys(data: dict[str, Any], keys: tuple[str, ...], model_name: str) -> None:
    """Verify that all required fields exist in a deserialized dictionary."""
    missing = [key for key in keys if key not in data]
    if missing:
        raise ValueError(
            f"Invalid {model_name} record: missing fields {', '.join(missing)}."
        )


@dataclass
class Book:
    """Represents a book in the library catalog."""

    isbn: str
    title: str
    author: str
    publication_year: int
    edition: str
    total_copies: int
    available_copies: int | None = None

    def __post_init__(self) -> None:
        self.isbn = validate_non_empty_str(self.isbn, "isbn")
        self.title = validate_non_empty_str(self.title, "title")
        self.author = validate_non_empty_str(self.author, "author")
        self.publication_year = validate_publication_year(self.publication_year)
        self.edition = validate_edition(self.edition)
        self.total_copies = validate_int(self.total_copies, "total_copies")
        if self.total_copies < 1:
            raise ValueError("total_copies must be at least 1.")

        if self.available_copies is None:
            self.available_copies = self.total_copies
        else:
            self.available_copies = validate_int(self.available_copies, "available_copies")
            if self.available_copies < 0 or self.available_copies > self.total_copies:
                raise ValueError("available_copies must be between 0 and total_copies.")

    def to_dict(self) -> dict[str, Any]:
        """Serialize book to a JSON-compatible dictionary."""
        return {
            "isbn": self.isbn,
            "title": self.title,
            "author": self.author,
            "publication_year": self.publication_year,
            "edition": self.edition,
            "total_copies": self.total_copies,
            "available_copies": self.available_copies,
        }

    @classmethod
    def from_dict(cls, data: Any) -> Book:
        """Create a validated Book instance from a dictionary."""
        record = _require_mapping(data, "Book")
        _require_keys(
            record,
            ("isbn", "title", "author", "publication_year", "edition", "total_copies"),
            "Book",
        )
        return cls(
            isbn=record["isbn"],
            title=record["title"],
            author=record["author"],
            publication_year=record["publication_year"],
            edition=record["edition"],
            total_copies=record["total_copies"],
            available_copies=record.get("available_copies"),
        )


@dataclass
class Reader:
    """Represents a registered library reader."""

    reader_id: str
    full_name: str
    email: str
    phone: str

    def __post_init__(self) -> None:
        self.reader_id = validate_non_empty_str(self.reader_id, "reader_id")
        self.full_name = validate_non_empty_str(self.full_name, "full_name")
        self.email = validate_email(self.email)
        self.phone = validate_phone(self.phone)

    def to_dict(self) -> dict[str, Any]:
        """Serialize reader to a JSON-compatible dictionary."""
        return {
            "reader_id": self.reader_id,
            "full_name": self.full_name,
            "email": self.email,
            "phone": self.phone,
        }

    @classmethod
    def from_dict(cls, data: Any) -> Reader:
        """Create a validated Reader instance from a dictionary."""
        record = _require_mapping(data, "Reader")
        _require_keys(record, ("reader_id", "full_name", "email", "phone"), "Reader")
        return cls(
            reader_id=record["reader_id"],
            full_name=record["full_name"],
            email=record["email"],
            phone=record["phone"],
        )


@dataclass
class Loan:
    """Represents a book loan to a reader."""

    loan_id: str
    isbn: str
    reader_id: str
    loan_date: str
    due_date: str
    return_date: str | None = None

    def __post_init__(self) -> None:
        self.loan_id = validate_non_empty_str(self.loan_id, "loan_id")
        self.isbn = validate_non_empty_str(self.isbn, "isbn")
        self.reader_id = validate_non_empty_str(self.reader_id, "reader_id")

        parsed_loan = parse_iso_date(self.loan_date, "loan_date")
        parsed_due = parse_iso_date(self.due_date, "due_date")
        if parsed_due < parsed_loan:
            raise ValueError("due_date cannot be earlier than loan_date.")

        self.loan_date = parsed_loan.isoformat()
        self.due_date = parsed_due.isoformat()

        if self.return_date is not None:
            parsed_return = parse_iso_date(self.return_date, "return_date")
            if parsed_return < parsed_loan:
                raise ValueError("return_date cannot be earlier than loan_date.")
            self.return_date = parsed_return.isoformat()

    def is_active(self) -> bool:
        """Return True when the book has not yet been returned."""
        return self.return_date is None

    def is_overdue(self, reference_date: date) -> bool:
        """Return True if active and reference_date is strictly after due_date."""
        if self.return_date is not None:
            return False
        return reference_date > date.fromisoformat(self.due_date)

    def is_due_soon(self, reference_date: date) -> bool:
        """Return True if active and due within DUE_SOON_DAYS (0 to 3 days inclusive)."""
        if self.return_date is not None:
            return False
        days_until_due = (date.fromisoformat(self.due_date) - reference_date).days
        return 0 <= days_until_due <= DUE_SOON_DAYS

    def status(self, reference_date: date) -> str:
        """Compute loan status: Returned, Overdue, Due Soon, or Active."""
        if self.return_date is not None:
            return "Returned"
        if self.is_overdue(reference_date):
            return "Overdue"
        if self.is_due_soon(reference_date):
            return "Due Soon"
        return "Active"

    def to_dict(self) -> dict[str, Any]:
        """Serialize loan to a JSON-compatible dictionary."""
        return {
            "loan_id": self.loan_id,
            "isbn": self.isbn,
            "reader_id": self.reader_id,
            "loan_date": self.loan_date,
            "due_date": self.due_date,
            "return_date": self.return_date,
        }

    @classmethod
    def from_dict(cls, data: Any) -> Loan:
        """Create a validated Loan instance from a dictionary."""
        record = _require_mapping(data, "Loan")
        _require_keys(
            record,
            ("loan_id", "isbn", "reader_id", "loan_date", "due_date"),
            "Loan",
        )
        return cls(
            loan_id=record["loan_id"],
            isbn=record["isbn"],
            reader_id=record["reader_id"],
            loan_date=record["loan_date"],
            due_date=record["due_date"],
            return_date=record.get("return_date"),
        )
