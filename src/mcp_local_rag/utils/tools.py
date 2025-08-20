#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on 2025-06-04 23:01:38 Wednesday

@author: Nikhil Kapila
"""

from typing import List
from ..search.models import SearchResult


def sort_by_score(results: List[SearchResult]) -> List[SearchResult]:
    """Sort results by similarity score."""
    return sorted(results, key=lambda x: x.score or 0.0, reverse=True)