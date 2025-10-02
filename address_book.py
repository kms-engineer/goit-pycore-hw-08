from collections import UserDict
from typing import Optional
from datetime import datetime, timedelta
from record import Record
from birthday_utils import get_birthday_for_year, move_to_monday_if_weekend
import os
import re
import pickle
import tempfile
from pathlib import Path

DATA_DIR = Path("data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

RESERVED_BASENAME = "addressbook"
DEFAULT_FILENAME = "addressbook.pkl"
DATE_FORMAT = "%d.%m.%Y"

class AddressBook(UserDict):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._current_filename: str = DEFAULT_FILENAME

    def add_record(self, record: Record) -> None:
        key = record.id
        if key in self.data:
            raise KeyError(f"Record with ID '{key}' already exists")
        self.data[key] = record

    def find(self, contact_name: str) -> Record:
        for record in self.data.values():
            if record.name.value == contact_name:
                return record
        raise KeyError("Contact not found")

    def find_by_id(self, record_id: str) -> Optional[Record]:
        return self.data.get(record_id)

    def delete(self, contact_name: str) -> None:
        record = self.find(contact_name)
        del self.data[record.id]

    def delete_by_id(self, record_id: str) -> None:
        if record_id not in self.data:
            raise KeyError("Record not found")
        del self.data[record_id]

    def get_upcoming_birthdays(self) -> list[dict]:
        upcoming_birthdays = []
        today = datetime.today().date()

        for record in self.data.values():
            if record.birthday is None:
                continue

            try:
                orig_birthday = datetime.strptime(record.birthday.value, DATE_FORMAT).date()
            except ValueError:
                continue

            try:
                congratulation_date = get_birthday_for_year(orig_birthday, today.year)
                if congratulation_date < today:
                    congratulation_date = get_birthday_for_year(orig_birthday, today.year + 1)

            except ValueError:
                continue

            next_7days = today + timedelta(days=7)
            if today <= congratulation_date <= next_7days:
                congratulation_date = move_to_monday_if_weekend(congratulation_date)
                upcoming_birthdays.append({
                    "name": record.name.value,
                    "congratulation_date": congratulation_date.strftime(DATE_FORMAT)
                })

        return upcoming_birthdays

    def set_filename(self, filename: str) -> None:
        self._current_filename = self.ensure_pkl_suffix(filename)

    def get_filename(self) -> str:
        return getattr(self, "_current_filename", DEFAULT_FILENAME)

    def save(self, filename: Optional[str] = None, *, user_provided: bool = False) -> None:
        target = filename if filename is not None else self.get_filename()
        if user_provided:
            self._raise_if_reserved(target)
        self.validate_address_book_filename(target)
        target = self.ensure_pkl_suffix(target)
        filepath = DATA_DIR / target

        tmp_file = None
        try:
            with tempfile.NamedTemporaryFile(
                    mode="wb", delete=False, dir=str(DATA_DIR), prefix=Path(target).stem + "_", suffix=".tmp"
            ) as tmp:
                tmp_file = Path(tmp.name)
                try:
                    os.chmod(tmp.name, 0o600)
                except OSError:
                    pass
                pickle.dump(self, tmp, protocol=pickle.HIGHEST_PROTOCOL)
                tmp.flush()
                os.fsync(tmp.fileno())
            os.replace(tmp_file, filepath)
            try:
                os.chmod(filepath, 0o600)
            except OSError:
                pass
            self.set_filename(target)
        except (OSError, pickle.PicklingError) as e:
            if tmp_file and tmp_file.exists():
                try:
                    tmp_file.unlink()
                except OSError:
                    pass
            raise IOError(f"Failed to save address book: {e}") from e

    @classmethod
    def _create_empty_book(cls, target: str) -> "AddressBook":
        address_book = cls()
        address_book.set_filename(target)
        return address_book

    @classmethod
    def load(cls, filename: str = "addressbook", *, user_provided: bool = False) -> "AddressBook":
        if user_provided:
            cls._raise_if_reserved(filename)
        cls.validate_address_book_filename(filename)
        target = cls.ensure_pkl_suffix(filename)
        filepath = DATA_DIR / target

        if not filepath.exists():
            return cls._create_empty_book(target)

        try:
            if filepath.stat().st_size == 0:
                return cls._create_empty_book(target)
        except OSError:
            return cls._create_empty_book(target)

        try:
            with open(filepath, "rb") as f:
                book = pickle.load(f)
            if not isinstance(book, cls):
                raise ValueError("Invalid data format")
            book.set_filename(target)
            return book
        except (OSError, pickle.UnpicklingError, EOFError, AttributeError, ValueError) as e:
            raise IOError(f"Failed to load address book: {e}") from e

    @staticmethod
    def ensure_pkl_suffix(filename: str) -> str:
        return filename if filename.endswith(".pkl") else f"{filename}.pkl"

    @staticmethod
    def validate_address_book_filename(filename: str) -> None:
        checks = [
            (not isinstance(filename, str) or not filename, "Filename must be a non-empty string"),
            (os.path.basename(filename) != filename, "Filename must not contain directories"),
            (len(filename) > 100, "Filename too long (max 100 characters)"),
            (filename.startswith('.'), "Filename must not start with '.'"),
            ('..' in filename, "Filename must not contain '..'"),
            (not re.fullmatch(r'[A-Za-z0-9_.-]+', filename), "Invalid characters in filename"),
            ('.' in filename and not filename.endswith('.pkl'), "Only .pkl files are allowed"),
        ]
        for cond, msg in checks:
            if cond:
                raise ValueError(msg)

    @staticmethod
    def _raise_if_reserved(filename: str) -> None:
        base = filename if '.' not in filename else filename[:-4]
        if base == RESERVED_BASENAME or filename == f"{RESERVED_BASENAME}.pkl":
            raise ValueError("Filename 'addressbook' is reserved. Please use a different name.")
