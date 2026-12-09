from decimal import Decimal

import pytest
from pydantic import ValidationError

from expense_tracker.models import Category, Expense


def test_valid_expense_defaults():
    e = Expense(amount="12.50", description="Lunch")
    assert e.amount == Decimal("12.50")
    assert e.category is Category.OTHER
    assert len(e.id) == 8


def test_ids_are_unique():
    a = Expense(amount="1", description="a")
    b = Expense(amount="1", description="b")
    assert a.id != b.id


@pytest.mark.parametrize("bad_amount", ["0", "-5", "abc", "1.234"])
def test_invalid_amounts_rejected(bad_amount):
    with pytest.raises(ValidationError):
        Expense(amount=bad_amount, description="x")


def test_empty_description_rejected():
    with pytest.raises(ValidationError):
        Expense(amount="5", description="")