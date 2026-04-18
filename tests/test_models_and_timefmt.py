import unittest

from videodoc.models import Chapter, VisualDocument
from videodoc.timefmt import format_timestamp


class ModelsAndTimefmtTest(unittest.TestCase):
    def test_format_timestamp_mm_ss(self) -> None:
        self.assertEqual(format_timestamp(38.4), "00:38")

    def test_visual_document_holds_chapters(self) -> None:
        doc = VisualDocument(
            title="t",
            overview="o",
            cover_sec=3.0,
            chapters=[
                Chapter(
                    title="c1",
                    start_sec=0.0,
                    end_sec=5.0,
                    summary="s",
                    frame_sec=2.0,
                )
            ],
        )

        self.assertEqual(doc.chapters[0].title, "c1")


if __name__ == "__main__":
    unittest.main()
