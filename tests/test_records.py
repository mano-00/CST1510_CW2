import pytest
import pandas as pd

from app_model.db import connect_database
from app_model.records import (
    add_record,
    count_records,
    delete_record,
    search_records,
    update_record,
)


def test_record_crud(tmp_path):
    """Check that a record can be added, found, updated and deleted."""
    conn = connect_database(tmp_path / "test.db")

    sample = pd.DataFrame({
        "name": ["alpha", "beta"],
        "stars": [10, 20]
    })
    sample.to_sql("records", conn, index=False)

    assert count_records(conn) == 2

    add_record(conn, {"name": "gamma", "stars": 30})
    assert count_records(conn) == 3

    found = search_records(conn, "name", "gamma")
    assert len(found) == 1
    row_id = int(found.iloc[0]["row_id"])

    assert update_record(conn, row_id, "stars", 99) == 1
    updated = search_records(conn, "name", "gamma")
    assert updated.iloc[0]["stars"] == 99

    assert delete_record(conn, row_id) == 1
    assert count_records(conn) == 2
    assert search_records(conn, "name", "gamma").empty

    conn.close()

def test_invalid_changes_leave_database_unchanged(tmp_path):
    """Invalid additions and updates cannot bypass screen validation."""
    conn = connect_database(tmp_path / "validation.db")
    try:
        pd.DataFrame({
            "name": ["alpha"],
            "stars": [10],
        }).to_sql("records", conn, index=False)

        with pytest.raises(ValueError):
            add_record(conn, {"name": "   ", "stars": 5})

        with pytest.raises(ValueError):
            update_record(conn, 1, "stars", -1)

        assert count_records(conn) == 1
        result = search_records(conn, "name", "alpha")
        assert result.iloc[0]["stars"] == 10
    finally:
        conn.close()
        