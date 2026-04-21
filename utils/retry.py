"""Exponential backoff for Graph API 429s. Phase F."""
from __future__ import annotations


def with_backoff(func, *, attempts: int = 5):
    raise NotImplementedError("Phase F")
