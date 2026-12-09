import pytest

from expense_tracker.models import Expense
from expense_tracker.storage import StorageError


def test_load_missing_file_returns_empty(store):
    assert store.load() == []


def test_add_then_load_roundtrip(store):
    e = Expense(amount="9.99", description="Coffee beans")
    store.add(e)
    assert store.load() == [e]


def test_delete_existing_and_missing(store):
    e = Expense(amount="5", description="x")
    store.add(e)
    assert store.delete(e.id) is True
    assert store.delete(e.id) is False
    assert store.load() == []


def test_corrupted_json_raises_storage_error(store, data_file):
    data_file.write_text("{not json")
    with pytest.raises(StorageError):
        store.load()


def test_wrong_schema_raises_storage_error(store, data_file):
    data_file.write_text('[{"foo": "bar"}]')
    with pytest.raises(StorageError):
        store.load()


def test_no_temp_file_left_behind(store, data_file):
    store.add(Expense(amount="1", description="x"))
    assert not data_file.with_suffix(".tmp").exists()