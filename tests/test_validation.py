import pytest

from app_model.validation import RepositoryValidator


def test_valid_repository():
    """A valid repository passes validation."""
    validator = RepositoryValidator()

    validator.validate_record({
        "name": "example",
        "stars": 10,
        "forks": 0,
        "open_issues": 2,
        "size_kb": 100,
        "archived": 0,
    })


@pytest.mark.parametrize(
    "column,value",
    [
        ("name", "   "),
        ("stars", -1),
        ("stars", 2.5),
        ("forks", -1),
        ("open_issues", -1),
        ("size_kb", -1),
        ("archived", 2),
    ],
)
def test_invalid_repository_value(column, value):
    """Invalid fields raise an error instead of being accepted."""
    validator = RepositoryValidator()

    with pytest.raises(ValueError):
        validator.validate_value(column, value)

@pytest.mark.parametrize(
    "values",
    [
        {"stars": 2},
        {"name": None, "stars": 2},
    ],
)
def test_missing_or_none_name_rejected(values):
    """A record must include a non-null repository name."""
    validator = RepositoryValidator()

    with pytest.raises(ValueError):
        validator.validate_record(values)