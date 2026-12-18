import sqlite3

import pandas as pd

from app_model.startup import initialise_database


def test_startup_loads_fresh_database(tmp_path):
    """A fresh database gets repository data and a users table."""
    csv_path = tmp_path / "sample.csv"
    pd.DataFrame({"name": ["alpha"], "stars": [10]}).to_csv(
        csv_path, index=False
    )

    with sqlite3.connect(":memory:") as conn:
        initialise_database(conn, csv_path)

        assert conn.execute(
            "SELECT name, stars FROM records"
        ).fetchall() == [("alpha", 10)]
        assert conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0


def test_startup_preserves_existing_data(tmp_path):
    """Running startup again preserves edits and intentional deletions."""
    csv_path = tmp_path / "sample.csv"
    pd.DataFrame({"name": ["alpha"], "stars": [10]}).to_csv(
        csv_path, index=False
    )

    with sqlite3.connect(":memory:") as conn:
        initialise_database(conn, csv_path)
        conn.execute("UPDATE records SET stars = 25")
        conn.commit()

        initialise_database(conn, csv_path)
        assert conn.execute("SELECT stars FROM records").fetchone()[0] == 25

        conn.execute("DELETE FROM records")
        conn.commit()

        initialise_database(conn, csv_path)
        assert conn.execute("SELECT COUNT(*) FROM records").fetchone()[0] == 0