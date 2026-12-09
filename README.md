# expense-tracker

A small typed CLI for tracking expenses, stored in a local JSON file.

## Install

Requires [uv](https://docs.astral.sh/uv/).

```bash
git clone <your-repo-url>
cd expense-tracker
uv sync
```

## Usage

```bash
uv run expense-tracker add 12.50 -c food -d "Lunch"
uv run expense-tracker list
uv run expense-tracker list -c food
uv run expense-tracker summary
uv run expense-tracker delete <id>
```

Categories: food, transport, housing, fun, other.

## Configuration

| Variable | Purpose | Default |
|---|---|---|
| `EXPENSE_DATA_FILE` | Path to the JSON data file | `~/.expense_tracker/expenses.json` |

## Development

```bash
uv run pytest
uv run ruff check .
```

## Layout

- `src/expense_tracker/models.py`: validated Expense model
- `src/expense_tracker/storage.py`: JSON persistence with atomic writes
- `src/expense_tracker/cli.py`: argparse commands
- `tests/`: pytest suite