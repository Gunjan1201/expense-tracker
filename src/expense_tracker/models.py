from datetime import date
from decimal import Decimal
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, Field


class Category(str, Enum):
    FOOD = "food"
    TRANSPORT = "transport"
    HOUSING = "housing"
    FUN = "fun"
    OTHER = "other"


class Expense(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex[:8])
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    category: Category = Category.OTHER
    description: str = Field(min_length=1, max_length=200)
    spent_on: date = Field(default_factory=date.today)