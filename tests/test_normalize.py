import unittest

from videodoc.normalize import normalize_document


class NormalizeTest(unittest.TestCase):
    def test_normalize_document_repairs_cover_and_frame_range(self) -> None:
        raw = {
            "title": "Video",
            "overview": "Summary",
            "cover_sec": 999,
            "chapters": [
                {
                    "title": "Intro",
                    "start_sec": 0,
                    "end_sec": 10,
                    "summary": "Part",
                    "frame_sec": 99,
                }
            ],
        }

        doc = normalize_document(raw, duration_sec=12)

        self.assertEqual(doc.cover_sec, 10)
        self.assertEqual(doc.chapters[0].frame_sec, 5)


if __name__ == "__main__":
    unittest.main()
