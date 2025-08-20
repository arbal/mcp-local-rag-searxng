import os
import requests
from typing import List, Optional
from .models import SearchResult, SearchClient


class SearxngError(Exception):
    """Custom exception for SearxNG client errors."""
    pass


class SearxngClient(SearchClient):
    """A search client for SearxNG."""

    def __init__(
        self,
        base_url: str,
        engines: Optional[str] = None,
        categories: Optional[str] = None,
        language: Optional[str] = None,
        safesearch: Optional[int] = None,
        timeout_ms: int = 8000,
    ):
        self.base_url = base_url.rstrip("/")
        self.params = {
            "format": "json",
            "engines": engines,
            "categories": categories,
            "language": language,
            "safesearch": safesearch,
        }
        # Filter out None values
        self.params = {k: v for k, v in self.params.items() if v is not None}
        self.timeout = timeout_ms / 1000  # convert to seconds

    def search(self, query: str, max_results: int = 10) -> List[SearchResult]:
        """
        Performs a web search using a SearxNG instance.

        Args:
            query: The search query.
            max_results: The maximum number of results to return.

        Returns:
            A list of SearchResult objects.

        Raises:
            SearxngError: If the request fails or the response is invalid.
        """
        params = self.params.copy()
        params["q"] = query

        try:
            response = requests.get(
                f"{self.base_url}/search",
                params=params,
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()

            if "results" not in data or not isinstance(data["results"], list):
                raise SearxngError("Invalid response schema: 'results' key missing or not a list")

            results = []
            for r in data["results"]:
                if len(results) >= max_results:
                    break
                results.append(
                    SearchResult(
                        title=r.get("title", ""),
                        url=r.get("url", ""),
                        body=r.get("content", r.get("snippet", "")),
                    )
                )
            return results

        except requests.exceptions.RequestException as e:
            raise SearxngError(f"Request failed: {e}") from e
        except ValueError as e:  # JSON decoding error
            raise SearxngError(f"Failed to decode JSON response: {e}") from e
