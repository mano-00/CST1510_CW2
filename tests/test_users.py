import sqlite3

import pytest

from app_model.schema import create_user_table
from app_model.users import (
    generate_hash,
    get_all_users,
    get_user,
    is_valid_hash,
    login_user,
    register_user,
)


@pytest.fixture
def conn():
    """Use a separate temporary database for each test."""
    connection = sqlite3.connect(":memory:")
    create_user_table(connection)
    yield connection
    connection.close()


def test_hash_uses_unique_salts():
    """The same password produces different, valid hashes."""
    password = "ExamplePass123!"
    first = generate_hash(password)
    second = generate_hash(password)

    assert first != second
    assert first != password
    assert is_valid_hash(password, first)
    assert is_valid_hash(password, second)


def test_register_stores_hash(conn):
    """Registration stores a hash rather than the password."""
    password = "ExamplePass123!"
    success, _ = register_user(conn, "tester", password)

    user = get_user(conn, "tester")
    assert success
    assert user is not None
    assert user[2] != password
    assert is_valid_hash(password, user[2])


def test_login_correct_password(conn):
    """An existing user can log in with the correct password."""
    register_user(conn, "tester", "ExamplePass123!")

    success, _ = login_user(conn, "tester", "ExamplePass123!")

    assert success


def test_login_wrong_password(conn):
    """An incorrect password is rejected."""
    register_user(conn, "tester", "ExamplePass123!")

    success, message = login_user(conn, "tester", "IncorrectPass123!")

    assert not success
    assert message == "Wrong username or password."


def test_login_unknown_user(conn):
    """An unknown username is rejected."""
    success, message = login_user(conn, "missing", "ExamplePass123!")

    assert not success
    assert message == "Wrong username or password."


def test_duplicate_username_case_insensitive(conn):
    """Changing letter case cannot bypass username uniqueness."""
    register_user(conn, "tester", "ExamplePass123!")

    success, _ = register_user(conn, "TESTER", "AnotherPass123!")

    assert not success
    assert len(get_all_users(conn)) == 1


def test_short_password_rejected(conn):
    """A password shorter than eight characters creates no user."""
    success, _ = register_user(conn, "tester", "short")

    assert not success
    assert get_user(conn, "tester") is None


def test_blank_username_rejected(conn):
    """A username containing only spaces creates no user."""
    success, _ = register_user(conn, "   ", "ExamplePass123!")

    assert not success
    assert get_all_users(conn) == []


def test_login_sql_injection_rejected(conn):
    """SQL-looking input cannot bypass login or remove users."""
    register_user(conn, "tester", "ExamplePass123!")

    success, _ = login_user(
        conn, "' OR 1=1 --", "ExamplePass123!"
    )

    assert not success
    assert len(get_all_users(conn)) == 1
    assert login_user(conn, "tester", "ExamplePass123!")[0]

def test_oversized_registration_password_rejected(conn):
    """Oversized UTF-8 passwords are rejected without creating a user."""
    success, _ = register_user(conn, "oversized", "é" * 37)

    assert not success
    assert get_user(conn, "oversized") is None


def test_oversized_login_password_rejected(conn):
    """An oversized login password produces a normal failure."""
    register_user(conn, "tester", "ExamplePass123!")

    success, message = login_user(conn, "tester", "x" * 73)

    assert not success
    assert message == "Wrong username or password."