class RepositoryAnalysis:
    """Analyse a table of GitHub repositories."""

    def __init__(self, data):
        """Store the dataset for this analysis object."""
        self.data = data

    def total_repositories(self):
        """Return the number of repositories."""
        return len(self.data)
        
    def language_counts(self):
        """Return the number of repositories for each language."""
        return self.data["language"].value_counts()

    def top_repositories(self, limit=5):
        """Return the highest-starred repositories."""
        return self.data.sort_values("stars", ascending=False).head(limit)