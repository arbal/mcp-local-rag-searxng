from ddgs import DDGS
from mediapipe.tasks.python import text

from typing import List, Dict
from importlib.resources import files
import os

from .utils.fetch import fetch_embedder, fetch_all_content, get_path_str
from .utils.tools import sort_by_score
from .searxng_provider import SearXNGProvider

from fastmcp import FastMCP

mcp = FastMCP("RAG Web Search. Can perform Web Searches.", 
              dependencies=["duckduckgo-search", "mediapipe", 
                                  "beautifulsoup4", "requests"])
    
def get_search_results(query: str, num_results: int) -> List[Dict]:
    """Get search results with SearXNG as primary, DDG as fallback"""
    
    # Try SearXNG first if configured
    searxng_url = os.getenv('SEARXNG_BASE_URL')
    if searxng_url:
        searxng = SearXNGProvider(searxng_url)
        if searxng.is_available():
            print(f"Using SearXNG at {searxng_url}")
            results = searxng.text(query, max_results=num_results)
            if results:  # If we got results, use them
                return results
            print("SearXNG returned no results, falling back to DDG")
        else:
            print("SearXNG not available, falling back to DDG")
    
    # Fallback to DDG (original behavior)
    print("Using DuckDuckGo")
    ddgs = DDGS()
    return ddgs.text(query, max_results=num_results)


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
    results = get_search_results(query, num_results)
    scored_results = sort_by_score(add_score_to_dict(query, results))
    top_results = scored_results[0:top_k]

    # fetch content using thread pool
    md_content = fetch_all_content(top_results)

    # formatted as dict
    return {
        "content": md_content
            }
    
def add_score_to_dict(query: str, results: List[Dict]) -> List[Dict]:
    """Add similarity scores to search results."""

    path = get_path_str(files('mcp_local_rag.embedder').joinpath('embedder.tflite'))
    embedder = fetch_embedder(path)
    query_embedding = embedder.embed(query)

    for i in results:
        i['score'] = text.TextEmbedder.cosine_similarity(
                        embedder.embed(i['body']).embeddings[0],
                        query_embedding.embeddings[0])

    return results

if __name__ == "__main__":
    mcp.run()