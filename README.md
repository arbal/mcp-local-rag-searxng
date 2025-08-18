<a href='https://github.com/nkapila6/mcp-local-rag/'><img src='images/rag.jpeg' width='200' height='200'></a>

<!-- omit from toc -->
# mcp-local-rag-searxng
"primitive" RAG-like web search model context protocol (MCP) server with SearXNG integration and DuckDuckGo fallback.

```mermaid
%%{init: {'theme': 'base'}}%%
flowchart TD
    A[User] -->|1.Submits LLM Query| B[Language Model]
    B -->|2.Sends Query| C[mcp-local-rag Tool]
    
    subgraph mcp-local-rag Processing
    C -->|Check SEARXNG_BASE_URL| D{SearXNG Available?}
    D -->|Yes| E[Search SearXNG Multi-Engine]
    D -->|No| F[Fallback to DuckDuckGo]
    E -->|No Results| F
    E -->|Results Found| G[Fetch Embeddings]
    F -->|Results Found| G
    G -->|MediaPipe Text Embedder| H[Rank by Similarity]
    H -->|Select top k results| I[Extract Content from URLs]
    end
    
    I -->|Returns Markdown from HTML content| B
    B -->|3.Generated response with context| J[Final LLM Output]
    J -->|4.Present result to user| A

    classDef default stroke:#333,stroke-width:2px;
    classDef process stroke:#333,stroke-width:2px;
    classDef input stroke:#333,stroke-width:2px;
    classDef output stroke:#333,stroke-width:2px;

    class A input;
    class B,C process;
    class I output;
```

# SearXNG Integration

This fork adds SearXNG support as the primary search provider, with DuckDuckGo as fallback. SearXNG provides:
- **Multi-engine aggregation**: Combines results from Google, Bing, and DuckDuckGo
- **Privacy-focused**: Self-hosted search without tracking
- **Result diversity**: Better coverage through multiple search engines

## Environment Variables

- `SEARXNG_BASE_URL`: URL of your SearXNG instance (e.g., `http://localhost:8080`)
  - If not set, uses DuckDuckGo only
  - If set but SearXNG unavailable, falls back to DuckDuckGo

# Installation
Locate your MCP config path [here](https://modelcontextprotocol.io/quickstart/user) or check your MCP client settings. 

### Local Development Build
Clone this repository and build locally:
```bash
git clone <this-fork-url>
cd mcp-local-rag-searxng
```

Then add this to your MCP server configuration:
```json
{
  "mcpServers": {
    "mcp-local-rag-searxng": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/mcp-local-rag-searxng", "mcp-local-rag"],
      "env": {
        "SEARXNG_BASE_URL": "http://localhost:8080"
      }
    }
  }
}
```

### Using Docker (recommended)
Ensure you have [Docker](https://www.docker.com) installed.<br>
Build and run locally:
```bash
# Build the image
docker build -t mcp-local-rag-searxng .

# Run with SearXNG configuration
docker run --rm -i --init \
  -e DOCKER_CONTAINER=true \
  -e SEARXNG_BASE_URL=http://host.docker.internal:8080 \
  mcp-local-rag-searxng
```

Add this to your MCP server configuration:
```json
{
  "mcpServers": {
    "mcp-local-rag-searxng": {
      "command": "docker",
      "args": [
        "run",
        "--rm",
        "-i",
        "--init",
        "-e",
        "DOCKER_CONTAINER=true",
        "-e",
        "SEARXNG_BASE_URL=http://host.docker.internal:8080",
        "mcp-local-rag-searxng"
      ]
    }
  }
}
```

# Setting up SearXNG

To use SearXNG as your primary search provider:

1. **Install SearXNG** using Docker:
```bash
docker run -d --name searxng -p 8080:8080 searxng/searxng:latest
```

2. **Configure the environment variable**:
```bash
export SEARXNG_BASE_URL=http://localhost:8080
```

3. **Test your setup**:
```bash
curl "http://localhost:8080/search?q=test&format=json"
```

The server will automatically detect and use SearXNG when available, falling back to DuckDuckGo if needed.

# MCP Clients
The MCP server should work with any MCP client that supports tool calling. Has been tested on the below clients.

- Claude Desktop
- Cursor
- Goose
- Others? You try!

# Examples on Claude Desktop
When an LLM (like Claude) is asked a question requiring recent web information, it will trigger `mcp-local-rag`.

When asked to fetch/lookup/search the web, the model prompts you to use MCP server for the chat.

In the example, have asked it about Google's latest Gemma models released yesterday. This is new info that Claude is not aware about.
<img src='images/mcp_prompted.png'>

## Result
`mcp-local-rag` performs a live web search, extracts context, and sends it back to the model—giving it fresh knowledge:

<img src='images/mcp_result.png'>

# Contributing
Have ideas or want to improve this project? Issues and pull requests are welcome!

# License
This project is licensed under the MIT License.
