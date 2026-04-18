import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from videodoc.cli import validate_args, write_outputs
from videodoc.models import Chapter, VideoAsset, VisualDocument


class CliValidationTest(unittest.TestCase):
    def test_validate_args_requires_video_url_for_mediakit(self) -> None:
        with self.assertRaisesRegex(ValueError, "video-url"):
            validate_args(
                input_path="input.mp4",
                video_url="",
                model="ep-test",
                requires_public_url=True,
            )

    def test_validate_args_allows_local_file_for_plain_ark(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "input.mp4"
            path.write_bytes(b"video")
            validate_args(
                input_path=str(path),
                video_url="",
                model="ep-test",
                requires_public_url=False,
            )

    def test_write_outputs_creates_document_and_meta_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_dir = Path(tmp_dir)
            asset = VideoAsset(
                source_path="/tmp/input.mp4",
                public_url="https://example.com/video.mp4",
                duration_sec=12.0,
                width=1920,
                height=1080,
            )
            doc = VisualDocument(
                title="Video Title",
                overview="Overview text",
                cover_sec=2.0,
                chapters=[
                    Chapter(
                        title="Opening",
                        start_sec=0.0,
                        end_sec=5.0,
                        summary="Chapter summary",
                        frame_sec=3.0,
                    )
                ],
            )
            raw_result = {
                "payload": {"model": "ep-test"},
                "raw_response": {"choices": []},
                "text": json.dumps(
                    {
                        "title": "Video Title",
                        "overview": "Overview text",
                        "cover_sec": 2.0,
                        "chapters": [],
                    }
                ),
            }

            extracted = []

            def fake_extract_frame(input_path: Path, output_path: Path, second: float) -> None:
                output_path.write_text(f"frame at {second}", encoding="utf-8")
                extracted.append((input_path, output_path, second))

            with patch("videodoc.cli.extract_frame", side_effect=fake_extract_frame):
                write_outputs(
                    input_path=Path("/tmp/input.mp4"),
                    output_dir=output_dir,
                    asset=asset,
                    document=doc,
                    provider_result=raw_result,
                )

            self.assertTrue((output_dir / "document.md").exists())
            self.assertTrue((output_dir / "assets" / "cover.jpg").exists())
            self.assertTrue((output_dir / "assets" / "chapter-01.jpg").exists())
            self.assertTrue((output_dir / "meta" / "ark-response.json").exists())
            self.assertEqual(len(extracted), 2)


if __name__ == "__main__":
    unittest.main()
