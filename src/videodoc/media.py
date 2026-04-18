"""Helpers for ffmpeg and ffprobe commands."""

from __future__ import annotations

from pathlib import Path


def build_ffprobe_command(input_path: Path) -> list[str]:
    return [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration:stream=width,height",
        "-of",
        "json",
        str(input_path),
    ]


def build_frame_extract_command(
    input_path: Path,
    output_path: Path,
    second: float,
) -> list[str]:
    return [
        "ffmpeg",
        "-y",
        "-ss",
        str(second),
        "-i",
        str(input_path),
        "-frames:v",
        "1",
        str(output_path),
    ]
