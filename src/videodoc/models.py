"""Domain models for videodoc."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class VideoAsset:
    source_path: str
    public_url: str
    duration_sec: float
    width: int
    height: int


@dataclass
class Chapter:
    title: str
    start_sec: float
    end_sec: float
    summary: str
    frame_sec: float


@dataclass
class VisualDocument:
    title: str
    overview: str
    cover_sec: float
    chapters: list[Chapter]
