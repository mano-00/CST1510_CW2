class RepositoryValidator:
    """Check repository fields before they are saved."""

    def __init__(self):
        self.count_fields = (
            "stars", "forks", "open_issues", "size_kb"
        )

    def validate_value(self, column, value):
        """Raise ValueError when a field contains an invalid value."""
        if column == "name" and not str(value).strip():
            raise ValueError("Repository name cannot be empty.")

        if column in self.count_fields:
            number = float(value)
            if number < 0 or not number.is_integer():
                raise ValueError(
                    f"{column} must be a whole number of 0 or more."
                )

        if column == "archived" and value not in (0, 1):
            raise ValueError("archived must be 0 or 1.")

    def validate_record(self, values):
        """Check every supplied field in a repository record."""
        for column, value in values.items():
            self.validate_value(column, value)