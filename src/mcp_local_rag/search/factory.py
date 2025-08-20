import os
import logging
from typing import List

from .models import SearchClient, SearchResult
from .ddg import DuckDuckGoClient
from .searxng import SearxngClient, SearxngError

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FallbackClient(SearchClient):
    """A client that falls back to a secondary client if the primary fails."""

    def __init__(self, primary: SearchClient, secondary: SearchClient, retries: int = 1, log_choice: bool = True):
        self.primary = primary
        self.secondary = secondary
        self.retries = retries
        self.log_provider_choice = log_choice

    def search(self, query: str, max_results: int = 10) -> List[SearchResult]:
        for attempt in range(self.retries):
            try:
                if self.log_provider_choice:
                    logger.info(f"Using primary search provider: {self.primary.__class__.__name__}")
                return self.primary.search(query, max_results)
            except SearxngError as e:
                logger.warning(
                    f"Primary search provider failed (attempt {attempt + 1}/{self.retries}): {e}"
                )

        if self.log_provider_choice:
            logger.warning(f"Falling back to secondary search provider: {self.secondary.__class__.__name__}")
        return self.secondary.search(query, max_results)


def get_search_client() -> SearchClient:
    """
    Factory function to get the appropriate search client based on environment variables.
    """
    search_provider = os.environ.get("SEARCH_PROVIDER", "auto").lower()
    searxng_base_url = os.environ.get("SEARXNG_BASE_URL")
    log_provider_choice = os.environ.get("SEARCH_LOG_PROVIDER_CHOICE", "true").lower() == "true"

    ddg_client = DuckDuckGoClient()

    if search_provider == "ddg":
        if log_provider_choice:
            logger.info("Using DuckDuckGo search provider as per configuration.")
        return ddg_client

    if searxng_base_url:
        searxng_client = SearxngClient(
            base_url=searxng_base_url,
            engines=os.environ.get("SEARXNG_ENGINES"),
            categories=os.environ.get("SEARXNG_CATEGORIES"),
            language=os.environ.get("SEARXNG_LANGUAGE"),
            safesearch=int(os.environ.get("SEARXNG_SAFERSEARCH")) if os.environ.get("SEARXNG_SAFERSEARCH") else None,
            timeout_ms=int(os.environ.get("SEARCH_TIMEOUT_MS", 8000)),
        )

        # Health check for SearxNG
        try:
            searxng_client.search("test", max_results=1)
            if log_provider_choice:
                logger.info("SearxNG health check passed.")
        except SearxngError as e:
            logger.warning(f"SearxNG health check failed: {e}. Falling back to DuckDuckGo.")
            return ddg_client

        if search_provider == "searxng":
             if log_provider_choice:
                logger.info("Using SearxNG search provider as per configuration.")
             return searxng_client

        # Auto mode with SearxNG as primary
        if log_provider_choice:
            logger.info("Using SearxNG with fallback to DuckDuckGo.")

        search_retries = int(os.environ.get("SEARCH_RETRIES", 1))
        return FallbackClient(searxng_client, ddg_client, retries=search_retries, log_choice=log_provider_choice)

    if search_provider == "searxng":
        logger.warning("SEARCH_PROVIDER is 'searxng' but SEARXNG_BASE_URL is not set. Falling back to DuckDuckGo.")

    if log_provider_choice:
        logger.info("Using DuckDuckGo search provider.")
    return ddg_client
