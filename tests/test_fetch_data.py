from unittest.mock import Mock, patch

import requests

from fetch_data import get_data


def test_get_data_success():
    """Return JSON when the API request succeeds."""
    expected = [{"name": "example", "stargazers_count": 10}]
    response = Mock()
    response.json.return_value = expected

    with patch("fetch_data.requests.get", return_value=response) as request:
        result = get_data("https://example.com/api", {"per_page": 100})

    assert result == expected
    request.assert_called_once_with(
        "https://example.com/api",
        params={"per_page": 100},
        timeout=15,
    )
    response.raise_for_status.assert_called_once()


def test_get_data_timeout(capsys):
    """A timeout returns None and explains the failure."""
    with patch(
        "fetch_data.requests.get",
        side_effect=requests.Timeout("Request timed out"),
    ):
        result = get_data("https://example.com/api", {})

    assert result is None
    assert "Could not get the data:" in capsys.readouterr().out


def test_get_data_http_error(capsys):
    """An HTTP error returns None without trying to read JSON."""
    response = Mock()
    response.raise_for_status.side_effect = requests.HTTPError(
        "503 Service Unavailable"
    )

    with patch("fetch_data.requests.get", return_value=response):
        result = get_data("https://example.com/api", {})

    assert result is None
    response.json.assert_not_called()
    assert "Could not get the data:" in capsys.readouterr().out