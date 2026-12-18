from pathlib import Path

import pandas as pd

from app_model.schema import create_user_table


RAW_FILE = Path(__file__).parent.parent / "DATA" / "raw.csv"


def initialise_database(conn, csv_path=RAW_FILE):
    """Create users and load repositories only when their table is missing."""
    create_user_table(conn)

    exists = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = ? AND name = ?",
        ("table", "records"),
    ).fetchone()

    if exists is None:
        data = pd.read_csv(csv_path)
        data.to_sql("records", conn, index=False)