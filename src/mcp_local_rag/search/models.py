from dataclasses import dataclass, field
from typing import List, Protocol, Optional


@dataclass
class SearchResult:
    """Represents a single search result."""
    title: str
    url: str
    body: str
    score: Optional[float] = field(default=None, repr=False)


class SearchClient(Protocol):
    """Protocol for a search client."""

    def search(self, query: str, max_results: int = 10) -> List[SearchResult]:
        """
        Performs a web search for the given query.

        Args:
            query: The search query.
            max_results: The maximum number of results to return.

        Returns:
            A list of SearchResult objects.
        """
        ...
