import os
from pathlib import Path

DEFAULT_DATA_FILE = Path.home() / ".expense_tracker" / "expenses.json"


def get_data_file() -> Path:
    """Data file location: EXPENSE_DATA_FILE env var, else the default."""
    raw = os.environ.get("EXPENSE_DATA_FILE")
    return Path(raw).expanduser() if raw else DEFAULT_DATA_FILE