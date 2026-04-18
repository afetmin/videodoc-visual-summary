"""Timestamp formatting helpers."""

from __future__ import annotations


def format_timestamp(second: float) -> str:
    total_seconds = max(0, int(second))
    minutes, seconds = divmod(total_seconds, 60)
    return f"{minutes:02d}:{seconds:02d}"
