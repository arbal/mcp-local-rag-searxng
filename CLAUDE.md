# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an MCP (Model Context Protocol) server that provides RAG-like web search functionality to language models. It combines web search (DuckDuckGo and SearXNG) with similarity-based content ranking using Google's MediaPipe text embeddings.

## Core Architecture

### Main Components:
- `main.py`: FastMCP server implementation with the primary `rag_search` tool
- `searxng_provider.py`: SearXNG search provider with fallback to DuckDuckGo
- `utils/fetch.py`: Content fetching, HTML parsing, and MediaPipe embedder initialization
- `utils/tools.py`: Utility functions for sorting results by similarity score
- `embedder/embedder.tflite`: Pre-trained TensorFlow Lite embedding model

### Search Flow:
1. Query received via MCP tool call
2. Search performed (SearXNG primary, DDG fallback)
3. Content fetched from top URLs with concurrent threading
4. Embeddings computed for query and search results
5. Results ranked by cosine similarity
6. Top-k results returned as markdown content

### Search Provider Logic:
- If `SEARXNG_BASE_URL` environment variable is set, attempts SearXNG first
- Falls back to DuckDuckGo if SearXNG unavailable or returns no results
- SearXNG uses multi-engine search (Google, Bing, DuckDuckGo) for result diversity

## Development Commands

### Running the Server
- **Direct execution**: `python -m mcp_local_rag.main`
- **Via uv**: `uv run mcp-local-rag` (requires uv installation)

### Building and Running with Docker
```bash
# Build the Docker image
docker build -t mcp-local-rag .

# Run the container
docker run --rm -i --init -e DOCKER_CONTAINER=true mcp-local-rag
```

### Environment Variables
- `SEARXNG_BASE_URL`: Optional SearXNG instance URL (e.g., `http://localhost:8080`)
- `DOCKER_CONTAINER`: Set to `true` when running in Docker

### Dependencies
- Uses `uv` for dependency management (see `pyproject.toml`)
- Key dependencies: `fastmcp`, `mediapipe`, `ddgs`, `beautifulsoup4`, `aiohttp`, `requests`

## Code Patterns

### MCP Tool Definition
```python
@mcp.tool()
def rag_search(query: str, num_results:int=10, top_k:int=5) -> Dict:
```

### Search Provider Pattern
- Primary provider: SearXNG (if configured)
- Fallback provider: DuckDuckGo Search (ddgs)
- Both return results in compatible format with `body` and `href` keys

### Content Processing
- HTML content extracted using BeautifulSoup with text normalization
- Content limited to 10,000 characters per URL
- Concurrent fetching using ThreadPoolExecutor (max 5 workers)
- MediaPipe embeddings with cosine similarity ranking

### Error Handling
- Graceful fallback between search providers
- Request timeouts (5s for content, 10s for search)
- Exception handling for network failures

## Testing

No formal test suite exists in the codebase. Manual testing is done through MCP client interactions (Claude Desktop, Cursor, etc.).

## Docker Build

Multi-stage Docker build using:
- Builder stage: `ghcr.io/astral-sh/uv:0.7-python3.10-bookworm-slim`
- Runtime stage: `python:3.10-slim-bookworm`
- Includes OpenCV/MediaPipe system dependencies (`libgl1`, `libglib2.0-0`)