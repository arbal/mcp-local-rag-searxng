from mediapipe.tasks.python import text
from typing import List, Dict
from importlib.resources import files

from .utils.fetch import fetch_embedder, fetch_all_content, get_path_str
from .utils.tools import sort_by_score
from .search.factory import get_search_client
from .search.models import SearchResult

from fastmcp import FastMCP

mcp = FastMCP("RAG Web Search. Can perform Web Searches.",
              dependencies=["duckduckgo-search", "mediapipe",
                                  "beautifulsoup4", "requests"])

@mcp.tool()
def rag_search(query: str, num_results:int=10, top_k:int=5) -> Dict:
    """
    Search the web for a given query. Give back context to the LLM
    with a RAG-like similarity sort.

    Args:
        query (str): The query to search for.
        num_results (int): Number of results to return.
        top_k (int): Use top "k" results for content.

    Returns:
        Dict of strings containing best search based on input query. Formatted in markdown.
    """
    search_client = get_search_client()
    results = search_client.search(query, max_results=num_results)

    scored_results = sort_by_score(add_score_to_results(query, results))
    top_results = scored_results[0:top_k]

    # fetch content using thread pool
    md_content = fetch_all_content(top_results)

    # formatted as dict
    return {
        "content": md_content
    }

def add_score_to_results(query: str, results: List[SearchResult]) -> List[SearchResult]:
    """Add similarity scores to search results."""

    path = get_path_str(files('mcp_local_rag.embedder').joinpath('embedder.tflite'))
    embedder = fetch_embedder(path)
    query_embedding = embedder.embed(query)

    for r in results:
        r.score = text.TextEmbedder.cosine_similarity(
            embedder.embed(r.body).embeddings[0],
            query_embedding.embeddings[0]
        )

    return results

if __name__ == "__main__":
    mcp.run()