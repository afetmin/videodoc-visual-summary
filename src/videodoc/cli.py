"""CLI entry points for videodoc."""

from __future__ import annotations

import argparse
import json
import subprocess
from dataclasses import asdict
from pathlib import Path

from videodoc.media import build_ffprobe_command, build_frame_extract_command
from videodoc.models import VideoAsset, VisualDocument
from videodoc.normalize import normalize_document
from videodoc.providers.doubao_ark import (
    MEDIAKIT_BASE_URL,
    build_api_config,
    request_visual_summary,
)
from videodoc.render_markdown import render_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="videodoc")
    subparsers = parser.add_subparsers(dest="command", required=True)

    convert_parser = subparsers.add_parser("convert")
    convert_parser.add_argument("input_path")
    convert_parser.add_argument("--mode", default="visual-summary")
    convert_parser.add_argument("--provider", default="doubao-ark")
    convert_parser.add_argument("--video-url", default="")
    convert_parser.add_argument("--model", required=True)
    convert_parser.add_argument("--output", default="out/report")
    convert_parser.add_argument("--fps", type=float, default=1.0)
    convert_parser.add_argument("--max-frames", type=int, default=80)
    convert_parser.add_argument("--max-pixels", type=int, default=677376)
    convert_parser.add_argument("--chapters", type=int, default=5)

    return parser


def validate_args(
    input_path: str,
    video_url: str,
    model: str,
    requires_public_url: bool,
) -> None:
    if requires_public_url and not video_url:
        raise ValueError("video-url is required")
    if video_url and not video_url.startswith(("http://", "https://")):
        raise ValueError("video-url must be public http or https")
    if not model:
        raise ValueError("model is required")
    if not Path(input_path).exists():
        raise ValueError(f"input file does not exist: {input_path}")


def probe_video(input_path: Path, public_url: str) -> VideoAsset:
    command = build_ffprobe_command(input_path)
    result = subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True,
    )
    data = json.loads(result.stdout)
    streams = data.get("streams", [])
    video_stream = streams[0] if streams else {}
    duration_sec = float(data.get("format", {}).get("duration", 0.0))
    return VideoAsset(
        source_path=str(input_path),
        public_url=public_url,
        duration_sec=duration_sec,
        width=int(video_stream.get("width", 0)),
        height=int(video_stream.get("height", 0)),
    )


def extract_frame(input_path: Path, output_path: Path, second: float) -> None:
    command = build_frame_extract_command(
        input_path=input_path,
        output_path=output_path,
        second=second,
    )
    subprocess.run(command, check=True, capture_output=True, text=True)


def write_outputs(
    input_path: Path,
    output_dir: Path,
    asset: VideoAsset,
    document: VisualDocument,
    provider_result: dict,
) -> None:
    assets_dir = output_dir / "assets"
    meta_dir = output_dir / "meta"
    assets_dir.mkdir(parents=True, exist_ok=True)
    meta_dir.mkdir(parents=True, exist_ok=True)

    cover_path = assets_dir / "cover.jpg"
    extract_frame(input_path, cover_path, document.cover_sec)
    for index, chapter in enumerate(document.chapters, start=1):
        extract_frame(
            input_path,
            assets_dir / f"chapter-{index:02d}.jpg",
            chapter.frame_sec,
        )

    markdown = render_markdown(document, source_name=input_path.name)
    (output_dir / "document.md").write_text(markdown, encoding="utf-8")
    (meta_dir / "input.json").write_text(
        json.dumps(asdict(asset), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (meta_dir / "ark-response.json").write_text(
        json.dumps(provider_result, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (meta_dir / "normalized.json").write_text(
        json.dumps(asdict(document), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (meta_dir / "run.json").write_text(
        json.dumps({"status": "ok"}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def run_convert(args: argparse.Namespace) -> Path:
    api_config = build_api_config()
    validate_args(
        input_path=args.input_path,
        video_url=args.video_url,
        model=args.model,
        requires_public_url=api_config["base_url"] == MEDIAKIT_BASE_URL,
    )

    input_path = Path(args.input_path)
    output_dir = Path(args.output)
    asset = probe_video(input_path, public_url=args.video_url)
    provider_result = request_visual_summary(
        model=args.model,
        input_path=input_path,
        video_url=args.video_url,
        chapter_count=args.chapters,
        fps=args.fps,
        max_frames=args.max_frames,
        max_pixels=args.max_pixels,
    )
    raw_document = json.loads(provider_result["text"])
    document = normalize_document(raw_document, duration_sec=asset.duration_sec)
    write_outputs(
        input_path=input_path,
        output_dir=output_dir,
        asset=asset,
        document=document,
        provider_result=provider_result,
    )
    return output_dir


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "convert":
        run_convert(args)
        return 0
    raise ValueError(f"unsupported command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())
