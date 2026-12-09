from pathlib import Path

from pydantic import TypeAdapter, ValidationError

from expense_tracker.models import Expense

_adapter = TypeAdapter(list[Expense])


class StorageError(Exception):
    """Raised when the data file can't be read or is corrupted."""


class ExpenseStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> list[Expense]:
        if not self.path.exists():
            return []
        try:
            raw = self.path.read_text(encoding="utf-8")
            if not raw.strip():
                return []
            return _adapter.validate_json(raw)
        except ValidationError as exc:
            raise StorageError(
                f"{self.path} is corrupted ({exc.error_count()} problems). "
                "Fix or delete the file."
            ) from exc
        except OSError as exc:
            raise StorageError(f"Cannot read {self.path}: {exc}") from exc

    def save(self, expenses: list[Expense]) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_bytes(_adapter.dump_json(expenses, indent=2))
            tmp.replace(self.path)  # atomic swap: no half-written file on crash
        except OSError as exc:
            raise StorageError(f"Cannot write {self.path}: {exc}") from exc

    def add(self, expense: Expense) -> None:
        expenses = self.load()
        expenses.append(expense)
        self.save(expenses)

    def delete(self, expense_id: str) -> bool:
        expenses = self.load()
        remaining = [e for e in expenses if e.id != expense_id]
        if len(remaining) == len(expenses):
            return False
        self.save(remaining)
        return True