import os
import tempfile
import unittest
from pathlib import Path

from videodoc.providers.doubao_ark import (
    build_api_config,
    build_api_key,
    build_chat_payload,
    build_prompt,
    build_responses_payload,
    extract_text_from_response,
    resolve_video_source,
)


class DoubaoArkTest(unittest.TestCase):
    def test_build_prompt_requires_simplified_chinese_output(self) -> None:
        prompt = build_prompt(5)

        self.assertIn("简体中文", prompt)
        self.assertIn("title、overview、summary", prompt)

    def test_build_chat_payload_contains_video_url_options(self) -> None:
        payload = build_chat_payload(
            model="ep-test",
            video_url="https://example.com/video.mp4",
            prompt="Summarize",
            fps=1.0,
            max_frames=80,
            max_pixels=677376,
        )

        part = payload["messages"][0]["content"][1]["video_url"]

        self.assertEqual(payload["model"], "ep-test")
        self.assertEqual(part["url"], "https://example.com/video.mp4")
        self.assertEqual(part["fps"], 1.0)
        self.assertEqual(part["max_frames"], 80)

    def test_build_api_key_combines_ark_and_mediakit_keys(self) -> None:
        old_ark = os.environ.get("ARK_API_KEY")
        old_media = os.environ.get("MEDIAKIT_API_KEY")
        try:
            os.environ["ARK_API_KEY"] = "ark"
            os.environ["MEDIAKIT_API_KEY"] = "media"
            self.assertEqual(build_api_key(), "ark/media")
        finally:
            if old_ark is None:
                os.environ.pop("ARK_API_KEY", None)
            else:
                os.environ["ARK_API_KEY"] = old_ark
            if old_media is None:
                os.environ.pop("MEDIAKIT_API_KEY", None)
            else:
                os.environ["MEDIAKIT_API_KEY"] = old_media

    def test_build_api_config_uses_plain_ark_without_mediakit_key(self) -> None:
        old_ark = os.environ.get("ARK_API_KEY")
        old_media = os.environ.get("MEDIAKIT_API_KEY")
        try:
            os.environ["ARK_API_KEY"] = "ark"
            os.environ.pop("MEDIAKIT_API_KEY", None)
            config = build_api_config()
            self.assertEqual(config["base_url"], "https://ark.cn-beijing.volces.com/api/v3")
            self.assertEqual(config["api_key"], "ark")
        finally:
            if old_ark is None:
                os.environ.pop("ARK_API_KEY", None)
            else:
                os.environ["ARK_API_KEY"] = old_ark
            if old_media is None:
                os.environ.pop("MEDIAKIT_API_KEY", None)
            else:
                os.environ["MEDIAKIT_API_KEY"] = old_media

    def test_resolve_video_source_encodes_local_file_for_plain_ark(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "sample.mp4"
            path.write_bytes(b"fake-video")
            source = resolve_video_source(
                input_path=path,
                video_url="",
                api_config={"base_url": "https://ark.cn-beijing.volces.com/api/v3", "api_key": "ark"},
            )
            self.assertTrue(source.startswith("data:video/mp4;base64,"))

    def test_build_responses_payload_supports_file_id_video(self) -> None:
        payload = build_responses_payload(
            model="doubao-seed-2-0-lite-260215",
            prompt="Summarize",
            video_input={"file_id": "file-123"},
            fps=1.0,
        )
        item = payload["input"][0]["content"][0]
        self.assertEqual(item["type"], "input_video")
        self.assertEqual(item["file_id"], "file-123")

    def test_build_responses_payload_supports_video_url(self) -> None:
        payload = build_responses_payload(
            model="doubao-seed-2-0-lite-260215",
            prompt="Summarize",
            video_input={"video_url": "https://example.com/video.mp4"},
            fps=1.0,
        )
        item = payload["input"][0]["content"][0]
        self.assertEqual(item["video_url"], "https://example.com/video.mp4")
        self.assertEqual(item["fps"], 1.0)

    def test_extract_text_from_response_prefers_assistant_output_text(self) -> None:
        raw = {
            "output": [
                {
                    "type": "reasoning",
                    "summary": [{"type": "summary_text", "text": "not json"}],
                },
                {
                    "type": "message",
                    "role": "assistant",
                    "content": [{"type": "output_text", "text": '{"title":"ok","overview":"x","cover_sec":0,"chapters":[]}'}],
                },
            ]
        }
        self.assertEqual(
            extract_text_from_response(raw),
            '{"title":"ok","overview":"x","cover_sec":0,"chapters":[]}',
        )


if __name__ == "__main__":
    unittest.main()
