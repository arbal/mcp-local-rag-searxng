import pytest
import requests
from mcp_local_rag.search.searxng import SearxngClient, SearxngError

MOCK_SEARXNG_RESPONSE = {
    "results": [
        {
            "title": "Test Title 1",
            "url": "https://example.com/1",
            "content": "Test content 1",
        },
        {
            "title": "Test Title 2",
            "url": "https://example.com/2",
            "snippet": "Test snippet 2",
        },
    ]
}

def test_searxng_client_success(mocker):
    """Test a successful search with the SearxngClient."""
    mock_response = mocker.Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = MOCK_SEARXNG_RESPONSE
    mocker.patch("requests.get", return_value=mock_response)

    client = SearxngClient(base_url="https://searxng.test")
    results = client.search("test query")

    assert len(results) == 2
    assert results[0].title == "Test Title 1"
    assert results[0].url == "https://example.com/1"
    assert results[0].body == "Test content 1"
    assert results[1].title == "Test Title 2"
    assert results[1].body == "Test snippet 2"
    requests.get.assert_called_once()

def test_searxng_client_http_error(mocker):
    """Test that SearxngClient raises SearxngError on HTTP error."""
    mock_response = mocker.Mock()
    mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError
    mocker.patch("requests.get", return_value=mock_response)

    client = SearxngClient(base_url="https://searxng.test")
    with pytest.raises(SearxngError):
        client.search("test query")

def test_searxng_client_timeout(mocker):
    """Test that SearxngClient raises SearxngError on timeout."""
    mocker.patch("requests.get", side_effect=requests.exceptions.Timeout)

    client = SearxngClient(base_url="https://searxng.test")
    with pytest.raises(SearxngError):
        client.search("test query")

def test_searxng_client_invalid_json(mocker):
    """Test that SearxngClient raises SearxngError on invalid JSON."""
    mock_response = mocker.Mock()
    mock_response.status_code = 200
    mock_response.json.side_effect = ValueError
    mocker.patch("requests.get", return_value=mock_response)

    client = SearxngClient(base_url="https://searxng.test")
    with pytest.raises(SearxngError):
        client.search("test query")

def test_searxng_client_missing_results_key(mocker):
    """Test that SearxngClient raises SearxngError if 'results' key is missing."""
    mock_response = mocker.Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"info": "some other data"}
    mocker.patch("requests.get", return_value=mock_response)

    client = SearxngClient(base_url="https://searxng.test")
    with pytest.raises(SearxngError, match="Invalid response schema"):
        client.search("test query")
