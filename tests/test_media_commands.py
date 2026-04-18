import unittest
from pathlib import Path

from videodoc.media import build_frame_extract_command


class MediaCommandsTest(unittest.TestCase):
    def test_build_frame_extract_command_uses_ss_and_one_frame(self) -> None:
        cmd = build_frame_extract_command(
            input_path=Path("input.mp4"),
            output_path=Path("out.jpg"),
            second=12.5,
        )

        self.assertEqual(cmd[:4], ["ffmpeg", "-y", "-ss", "12.5"])
        self.assertEqual(cmd[-3:-1], ["-frames:v", "1"])


if __name__ == "__main__":
    unittest.main()
