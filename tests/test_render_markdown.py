import unittest

from videodoc.models import Chapter, VisualDocument
from videodoc.render_markdown import render_markdown


class RenderMarkdownTest(unittest.TestCase):
    def test_render_markdown_contains_cover_and_time_ranges(self) -> None:
        doc = VisualDocument(
            title="Video Title",
            overview="Overview text",
            cover_sec=2.0,
            chapters=[
                Chapter(
                    title="Opening",
                    start_sec=0.0,
                    end_sec=38.0,
                    summary="Chapter summary",
                    frame_sec=10.0,
                )
            ],
        )

        md = render_markdown(doc, source_name="input.mp4")

        self.assertIn("# Video Title", md)
        self.assertIn("assets/cover.jpg", md)
        self.assertIn("**Time Range:** 00:00 - 00:38", md)


if __name__ == "__main__":
    unittest.main()
