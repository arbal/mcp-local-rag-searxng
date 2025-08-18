#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SearXNG search provider for mcp-local-rag

@author: Fork contributor
"""

import requests
from typing import List, Dict, Optional
import os


class SearXNGProvider:
    """SearXNG search provider that mimics DDG result format"""
    
    def __init__(self, base_url: str = None):
        self.base_url = base_url or os.getenv('SEARXNG_BASE_URL', 'http://localhost:8080')
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'mcp-local-rag-searxng/1.0'
        })
    
    def text(self, query: str, max_results: int = 10) -> List[Dict]:
        """
        Search SearXNG and return results in DDG-compatible format
        
        Args:
            query: Search query string
            max_results: Maximum number of results to return
            
        Returns:
            List of dicts with 'body' and 'href' keys (DDG format)
        """
        try:
            # SearXNG API call
            response = self.session.get(
                f"{self.base_url}/search",
                params={
                    'q': query,
                    'format': 'json',
                    'engines': 'google,bing,duckduckgo',  # Multi-engine for diversity
                },
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            results = data.get('results', [])
            
            # Convert SearXNG format to DDG format
            ddg_format = []
            for result in results[:max_results]:
                ddg_format.append({
                    'body': result.get('content', result.get('title', '')),
                    'href': result.get('url', ''),
                    'title': result.get('title', ''),
                    # Keep original data for debugging
                    '_searxng_engine': result.get('engine', 'unknown')
                })
            
            return ddg_format
            
        except Exception as e:
            print(f"SearXNG search failed: {e}")
            # Return empty list instead of crashing
            return []
    
    def is_available(self) -> bool:
        """Check if SearXNG instance is reachable"""
        try:
            response = self.session.get(f"{self.base_url}/search", 
                                      params={'q': 'test', 'format': 'json'}, 
                                      timeout=5)
            return response.status_code == 200
        except:
            return False