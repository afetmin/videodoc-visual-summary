"""Markdown rendering."""

from __future__ import annotations

from videodoc.models import VisualDocument
from videodoc.timefmt import format_timestamp


def render_markdown(doc: VisualDocument, source_name: str) -> str:
    lines = [
        f"# {doc.title}",
        "",
        f"> Source: {source_name}",
        "> Mode: visual-summary",
        "",
        "![Cover](assets/cover.jpg)",
        "",
        "## Overview",
        "",
        doc.overview,
    ]

    for index, chapter in enumerate(doc.chapters, start=1):
        lines.extend(
            [
                "",
                f"## Chapter {index}: {chapter.title}",
                "",
                f"![Chapter Image](assets/chapter-{index:02d}.jpg)",
                "",
                f"**Time Range:** {format_timestamp(chapter.start_sec)} - {format_timestamp(chapter.end_sec)}",
                "",
                chapter.summary,
            ]
        )

    lines.append("")
    return "\n".join(lines)
