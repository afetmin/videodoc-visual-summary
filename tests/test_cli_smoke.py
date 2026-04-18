import unittest

from videodoc.cli import build_parser


class CliSmokeTest(unittest.TestCase):
    def test_parser_accepts_visual_summary_mode(self) -> None:
        parser = build_parser()
        args = parser.parse_args(
            [
                "convert",
                "input.mp4",
                "--model",
                "ep-test",
            ]
        )

        self.assertEqual(args.command, "convert")
        self.assertEqual(args.mode, "visual-summary")
        self.assertEqual(args.provider, "doubao-ark")


if __name__ == "__main__":
    unittest.main()
