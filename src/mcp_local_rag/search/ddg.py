from ddgs import DDGS
from typing import List
from .models import SearchResult, SearchClient


class DuckDuckGoClient(SearchClient):
    """A search client that uses the DuckDuckGo search engine."""

    def search(self, query: str, max_results: int = 10) -> List[SearchResult]:
        """
        Performs a web search using DuckDuckGo.

        Args:
            query: The search query.
            max_results: The maximum number of results to return.

        Returns:
            A list of SearchResult objects.
        """
        with DDGS() as ddgs:
            results = ddgs.text(query, max_results=max_results)
            return [
                SearchResult(
                    title=r["title"],
                    url=r["href"],
                    body=r["body"],
                )
                for r in results
            ]
