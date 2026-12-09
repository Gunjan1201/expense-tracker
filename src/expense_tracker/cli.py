import argparse
import sys
from collections import defaultdict
from decimal import Decimal

from pydantic import ValidationError

from expense_tracker.config import get_data_file
from expense_tracker.models import Category, Expense
from expense_tracker.storage import ExpenseStore, StorageError

import asyncio
from expense_tracker.rates import RatesError, fetch_rates


def cmd_add(store: ExpenseStore, args: argparse.Namespace) -> int:
    expense = Expense(
        amount=args.amount,
        category=Category(args.category),
        description=args.description,
    )
    store.add(expense)
    print(f"Added {expense.id}: {expense.amount} [{expense.category.value}] {expense.description}")
    return 0


def cmd_list(store: ExpenseStore, args: argparse.Namespace) -> int:
    expenses = store.load()
    if args.category:
        expenses = [e for e in expenses if e.category.value == args.category]
    if not expenses:
        print("No expenses found.")
        return 0
    for e in sorted(expenses, key=lambda e: e.spent_on):
        print(f"{e.id}  {e.spent_on}  {e.amount:>9}  {e.category.value:<10} {e.description}")
    return 0


def cmd_summary(store: ExpenseStore, args: argparse.Namespace) -> int:
    totals: dict[str, Decimal] = defaultdict(Decimal)
    for e in store.load():
        totals[e.category.value] += e.amount
    if not totals:
        print("No expenses found.")
        return 0
    for cat, total in sorted(totals.items(), key=lambda kv: kv[1], reverse=True):
        print(f"{cat:<10} {total:>10}")
    print(f"{'TOTAL':<10} {sum(totals.values(), Decimal('0')):>10}")
    return 0


def cmd_delete(store: ExpenseStore, args: argparse.Namespace) -> int:
    if store.delete(args.id):
        print(f"Deleted {args.id}")
        return 0
    print(f"Error: no expense with id '{args.id}'", file=sys.stderr)
    return 1

def cmd_convert(store: ExpenseStore, args: argparse.Namespace) -> int:
    total = sum((e.amount for e in store.load()), Decimal("0"))
    try:
        rates = asyncio.run(fetch_rates(args.base, args.to))
    except RatesError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Total: {total} {args.base}")
    for currency, rate in rates.items():
        print(f"  {currency}: {(total * rate).quantize(Decimal('0.01'))}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    categories = [c.value for c in Category]
    parser = argparse.ArgumentParser(prog="expense-tracker")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="add an expense")
    p_add.add_argument("amount", help="e.g. 12.50")
    p_add.add_argument("-c", "--category", choices=categories, default="other")
    p_add.add_argument("-d", "--description", required=True)
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="list expenses")
    p_list.add_argument("-c", "--category", choices=categories)
    p_list.set_defaults(func=cmd_list)

    p_sum = sub.add_parser("summary", help="totals per category")
    p_sum.set_defaults(func=cmd_summary)

    p_del = sub.add_parser("delete", help="delete by id")
    p_del.add_argument("id")
    p_del.set_defaults(func=cmd_delete)

    p_conv = sub.add_parser("convert", help="convert your total to other currencies")
    p_conv.add_argument("--base", default="USD")
    p_conv.add_argument("--to", nargs="+", required=True)
    p_conv.set_defaults(func=cmd_convert)
    
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    store = ExpenseStore(get_data_file())
    try:
        return args.func(store, args)
    except ValidationError as exc:
        for err in exc.errors():
            field = ".".join(str(p) for p in err["loc"])
            print(f"Invalid {field}: {err['msg']}", file=sys.stderr)
        return 2
    except StorageError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())