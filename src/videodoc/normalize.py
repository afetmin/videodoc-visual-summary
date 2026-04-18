"""Normalization for provider output."""

from __future__ import annotations

from videodoc.models import Chapter, VisualDocument


def _clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(upper, value))


def normalize_document(raw: dict, duration_sec: float) -> VisualDocument:
    chapters = []
    for item in raw["chapters"]:
        start_sec = _clamp(float(item["start_sec"]), 0.0, duration_sec)
        end_sec = _clamp(float(item["end_sec"]), start_sec, duration_sec)
        frame_sec = float(item["frame_sec"])
        if frame_sec < start_sec or frame_sec > end_sec:
            frame_sec = (start_sec + end_sec) / 2
        chapters.append(
            Chapter(
                title=str(item["title"]),
                start_sec=start_sec,
                end_sec=end_sec,
                summary=str(item["summary"]),
                frame_sec=frame_sec,
            )
        )

    cover_sec = _clamp(float(raw["cover_sec"]), 0.0, duration_sec)
    if chapters and cover_sec > chapters[0].end_sec:
        cover_sec = chapters[0].end_sec

    return VisualDocument(
        title=str(raw["title"]),
        overview=str(raw["overview"]),
        cover_sec=cover_sec,
        chapters=chapters,
    )
