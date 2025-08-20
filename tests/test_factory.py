import pytest
from unittest.mock import patch, MagicMock
from mcp_local_rag.search.factory import get_search_client, FallbackClient
from mcp_local_rag.search.ddg import DuckDuckGoClient
from mcp_local_rag.search.searxng import SearxngClient, SearxngError

def test_factory_ddg_provider():
    """Test that DDG client is returned when SEARCH_PROVIDER is 'ddg'."""
    with patch.dict("os.environ", {"SEARCH_PROVIDER": "ddg"}):
        client = get_search_client()
        assert isinstance(client, DuckDuckGoClient)

def test_factory_searxng_provider_no_url():
    """Test that DDG client is returned if provider is 'searxng' but no URL is set."""
    with patch.dict("os.environ", {"SEARCH_PROVIDER": "searxng"}, clear=True):
        client = get_search_client()
        assert isinstance(client, DuckDuckGoClient)

@patch("mcp_local_rag.search.factory.SearxngClient.search", return_value=[])
def test_factory_searxng_provider_with_url(mock_search):
    """Test that SearxngClient is returned when configured correctly."""
    with patch.dict("os.environ", {"SEARCH_PROVIDER": "searxng", "SEARXNG_BASE_URL": "https://searxng.test"}):
        client = get_search_client()
        assert isinstance(client, SearxngClient)
        mock_search.assert_called_once_with("test", max_results=1) # Health check

@patch("mcp_local_rag.search.factory.SearxngClient.search", side_effect=SearxngError)
def test_factory_searxng_health_check_fails(mock_search):
    """Test that DDG client is returned if SearxNG health check fails."""
    with patch.dict("os.environ", {"SEARXNG_BASE_URL": "https://searxng.test"}):
        client = get_search_client()
        assert isinstance(client, DuckDuckGoClient)

def test_factory_auto_mode_no_searxng():
    """Test that DDG is used in auto mode when SearxNG is not configured."""
    with patch.dict("os.environ", {}, clear=True):
        client = get_search_client()
        assert isinstance(client, DuckDuckGoClient)

@patch("mcp_local_rag.search.factory.SearxngClient.search", return_value=[])
def test_factory_auto_mode_with_searxng(mock_search):
    """Test that FallbackClient is returned in auto mode with healthy SearxNG."""
    with patch.dict("os.environ", {"SEARXNG_BASE_URL": "https://searxng.test"}):
        client = get_search_client()
        assert isinstance(client, FallbackClient)
        assert isinstance(client.primary, SearxngClient)
        assert isinstance(client.secondary, DuckDuckGoClient)

def test_fallback_client_primary_succeeds(mocker):
    """Test that the primary client is used when it succeeds."""
    primary_client = MagicMock(spec=SearxngClient)
    primary_client.search.return_value = ["primary result"]
    secondary_client = MagicMock(spec=DuckDuckGoClient)

    fallback_client = FallbackClient(primary_client, secondary_client)
    result = fallback_client.search("query")

    assert result == ["primary result"]
    primary_client.search.assert_called_once_with("query", 10)
    secondary_client.search.assert_not_called()

def test_fallback_client_primary_fails(mocker):
    """Test that the secondary client is used when the primary fails."""
    primary_client = MagicMock(spec=SearxngClient)
    primary_client.search.side_effect = SearxngError("Primary failed")
    secondary_client = MagicMock(spec=DuckDuckGoClient)
    secondary_client.search.return_value = ["secondary result"]

    fallback_client = FallbackClient(primary_client, secondary_client)
    result = fallback_client.search("query")

    assert result == ["secondary result"]
    primary_client.search.assert_called_once_with("query", 10)
    secondary_client.search.assert_called_once_with("query", 10)
