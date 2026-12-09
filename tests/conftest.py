import pytest

from expense_tracker.storage import ExpenseStore


@pytest.fixture
def data_file(tmp_path, monkeypatch):
    path = tmp_path / "expenses.json"
    monkeypatch.setenv("EXPENSE_DATA_FILE", str(path))
    return path


@pytest.fixture
def store(data_file):
    return ExpenseStore(data_file)