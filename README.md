# expense-tracker

A small, typed command-line tool for tracking personal expenses. Data is stored in a local JSON file, validated with Pydantic, and covered by a pytest suite.

## Features

- Add, list, filter, summarize, and delete expenses from the terminal
- Exact money math using `Decimal` (no floating-point rounding bugs)
- Input validation: positive amounts, max 2 decimal places, fixed categories
- Safe storage: atomic writes, and a clear error (not a traceback) if the data file is corrupted
- Configurable data file location via an environment variable
- Optional: convert your total into other currencies using concurrent async API calls

## Requirements

- Python 3.12 or newer (uv installs it for you if needed)
- [uv](https://docs.astral.sh/uv/) for dependency management
- Git

## Installation

```bash
git clone https://github.com/<your-username>/expense-tracker.git
cd expense-tracker
uv sync
```

`uv sync` creates a `.venv` and installs the exact versions pinned in `uv.lock`.

## Usage

Run commands with `uv run` so they execute inside the project's environment.

```bash
# Add an expense (amount, optional category, required description)
uv run expense-tracker add 12.50 -c food -d "Lunch"
uv run expense-tracker add 45 -c transport -d "Train pass"

# List all expenses, or filter by category
uv run expense-tracker list
uv run expense-tracker list -c food

# Totals per category, plus a grand total
uv run expense-tracker summary

# Delete by id (the id is shown in the list output)
uv run expense-tracker delete a1b2c3d4

# Convert your total into other currencies (needs internet)
uv run expense-tracker convert --base USD --to EUR GBP CAD
```

Run `uv run expense-tracker --help` or `uv run expense-tracker <command> --help` for details.

### Categories

`food`, `transport`, `housing`, `fun`, `other` (default)

### Example output

```text
$ uv run expense-tracker list
3f9a1c2b  2026-12-09      12.50  food       Lunch
b81d44e0  2026-12-09      45.00  transport  Train pass

$ uv run expense-tracker summary
transport       45.00
food            12.50
TOTAL           57.50
```

## Configuration

| Variable | Purpose | Default |
|---|---|---|
| `EXPENSE_DATA_FILE` | Path to the JSON data file | `~/.expense_tracker/expenses.json` |

**Windows (PowerShell):**

```powershell
$env:EXPENSE_DATA_FILE = ".\data\test.json"
```

**macOS / Linux:**

```bash
export EXPENSE_DATA_FILE=./data/test.json
```

See `.env.example` for a sample. The variable only lasts for the current terminal session.

## Exit codes

| Code | Meaning |
|---|---|
| `0` | Success |
| `1` | Runtime error (unknown id, corrupted or unreadable data file, network failure) |
| `2` | Invalid input (for example a negative amount) |

## Development

```bash
uv run pytest -v          # run the test suite
uv run ruff check .       # lint
uv run ruff format .      # format
```

Tests use temporary directories and a mocked network, so they never touch your real data or the internet.

## Project layout

```text
expense-tracker/
├── src/expense_tracker/
│   ├── models.py     # Expense and Category models with validation
│   ├── config.py     # Reads the data file location from the environment
│   ├── storage.py    # JSON persistence with atomic writes
│   ├── cli.py        # argparse commands
│   └── rates.py      # Async exchange-rate fetching (optional feature)
├── tests/
│   ├── conftest.py   # Shared fixtures
│   ├── test_models.py
│   ├── test_storage.py
│   ├── test_cli.py
│   └── test_rates.py
├── pyproject.toml
├── uv.lock
└── .env.example
```

## Design notes

- **`Decimal` for money:** floats cannot represent values like `0.1` exactly.
- **`default_factory` for ids and dates:** each new expense gets its own id and date, instead of one value computed at import time.
- **Atomic writes:** data is written to a `.tmp` file and then swapped in, so a crash mid-write cannot corrupt the real file.
- **`main()` returns an exit code:** the CLI can be tested directly without launching a subprocess.
- **One `StorageError` type:** the CLI handles all storage failures in one place.

## Troubleshooting

| Problem | Fix |
|---|---|
| `uv` is not recognized | Add `%USERPROFILE%\.local\bin` to your PATH and restart the terminal |
| `ModuleNotFoundError: expense_tracker` | Run `uv sync` and select the `.venv` interpreter in VS Code |
| `corrupted` error on `list` | Fix or delete the data file shown in the error message |
| `convert` fails | Check your internet connection and the current API URL in `rates.py` |

## License

MIT (or choose your own).
