"""Doubao ARK provider via AI MediaKit."""

from __future__ import annotations

import base64
import json
import mimetypes
import os
from pathlib import Path
import time
from typing import Any
from urllib import request

ARK_BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"
MEDIAKIT_BASE_URL = "https://amk-ark.cn-beijing.volces.com/api/v1"
MAX_DIRECT_VIDEO_BYTES = 50 * 1024 * 1024


def build_api_key() -> str:
    ark_api_key = os.environ.get("ARK_API_KEY", "").strip()
    mediakit_api_key = os.environ.get("MEDIAKIT_API_KEY", "").strip()
    if not ark_api_key:
        raise ValueError("ARK_API_KEY is required")
    if mediakit_api_key:
        return f"{ark_api_key}/{mediakit_api_key}"
    return ark_api_key


def build_api_config() -> dict[str, str]:
    api_key = build_api_key()
    if "/" in api_key:
        return {
            "base_url": MEDIAKIT_BASE_URL,
            "api_key": api_key,
        }
    return {
        "base_url": ARK_BASE_URL,
        "api_key": api_key,
    }


def resolve_video_source(
    input_path: Path,
    video_url: str,
    api_config: dict[str, str],
) -> str:
    if video_url:
        return video_url
    if api_config["base_url"] == MEDIAKIT_BASE_URL:
        raise ValueError("video-url is required when using AI MediaKit")
    if input_path.stat().st_size > MAX_DIRECT_VIDEO_BYTES:
        raise ValueError("local video is too large for direct ARK base64 input")
    mime_type = mimetypes.guess_type(str(input_path))[0] or "video/mp4"
    encoded = base64.b64encode(input_path.read_bytes()).decode("ascii")
    return f"data:{mime_type};base64,{encoded}"


def build_prompt(chapter_count: int) -> str:
    return (
        "请对视频进行视觉理解，并且只返回严格 JSON。"
        f"请按语义切分为约 {chapter_count} 个章节。"
        '返回 schema 为 {"title": str, "overview": str, "cover_sec": number, '
        '"chapters": [{"title": str, "start_sec": number, "end_sec": number, '
        '"summary": str, "frame_sec": number}]}。'
        "title、overview、summary 以及 chapters.title 必须全部使用简体中文。"
        "时间统一使用秒数，可以带小数。"
        "不要输出 markdown 代码块，不要输出解释，不要输出思考过程，不要输出 JSON 以外的任何文本。"
    )


def build_chat_payload(
    model: str,
    video_url: str,
    prompt: str,
    fps: float,
    max_frames: int,
    max_pixels: int,
) -> dict[str, Any]:
    return {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "video_url",
                        "video_url": {
                            "url": video_url,
                            "fps": fps,
                            "max_frames": max_frames,
                            "max_pixels": max_pixels,
                        },
                    },
                ],
            }
        ],
        "stream": False,
    }


def build_responses_payload(
    model: str,
    prompt: str,
    video_input: dict[str, str],
    fps: float,
) -> dict[str, Any]:
    video_item: dict[str, Any] = {"type": "input_video"}
    if "file_id" in video_input:
        video_item["file_id"] = video_input["file_id"]
    else:
        video_item["video_url"] = video_input["video_url"]
        video_item["fps"] = fps

    return {
        "model": model,
        "input": [
            {
                "role": "user",
                "content": [
                    video_item,
                    {
                        "type": "input_text",
                        "text": prompt,
                    },
                ],
            }
        ],
    }


def _json_request(
    url: str,
    api_key: str,
    payload: dict[str, Any],
    timeout: float,
) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    req = request.Request(
        url=url,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def _build_upload_body(input_path: Path, fps: float) -> tuple[str, bytes]:
    boundary = "----videodoc-boundary"
    mime_type = mimetypes.guess_type(str(input_path))[0] or "application/octet-stream"
    parts = [
        f"--{boundary}\r\n".encode("utf-8"),
        b'Content-Disposition: form-data; name="purpose"\r\n\r\n',
        b"user_data\r\n",
        f"--{boundary}\r\n".encode("utf-8"),
        b'Content-Disposition: form-data; name="preprocess_configs[video][fps]"\r\n\r\n',
        f"{fps}\r\n".encode("utf-8"),
        f"--{boundary}\r\n".encode("utf-8"),
        (
            f'Content-Disposition: form-data; name="file"; filename="{input_path.name}"\r\n'
            f"Content-Type: {mime_type}\r\n\r\n"
        ).encode("utf-8"),
        input_path.read_bytes(),
        b"\r\n",
        f"--{boundary}--\r\n".encode("utf-8"),
    ]
    return f"multipart/form-data; boundary={boundary}", b"".join(parts)


def upload_video_file(
    input_path: Path,
    fps: float,
    api_config: dict[str, str],
    timeout: float,
) -> dict[str, Any]:
    content_type, body = _build_upload_body(input_path, fps)
    req = request.Request(
        url=f"{api_config['base_url']}/files",
        data=body,
        headers={
            "Authorization": f"Bearer {api_config['api_key']}",
            "Content-Type": content_type,
        },
        method="POST",
    )
    with request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def retrieve_file(
    file_id: str,
    api_config: dict[str, str],
    timeout: float,
) -> dict[str, Any]:
    req = request.Request(
        url=f"{api_config['base_url']}/files/{file_id}",
        headers={"Authorization": f"Bearer {api_config['api_key']}"},
        method="GET",
    )
    with request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def wait_for_file_processing(
    file_id: str,
    api_config: dict[str, str],
    timeout: float,
    poll_interval: float = 2.0,
) -> dict[str, Any]:
    deadline = time.time() + timeout
    file_info = retrieve_file(file_id, api_config=api_config, timeout=timeout)
    while file_info.get("status") == "processing":
        if time.time() >= deadline:
            raise TimeoutError(f"timed out waiting for file processing: {file_id}")
        time.sleep(poll_interval)
        file_info = retrieve_file(file_id, api_config=api_config, timeout=timeout)
    return file_info


def extract_text_from_response(raw: dict[str, Any]) -> str:
    if isinstance(raw.get("output_text"), str):
        return raw["output_text"]

    if "output" in raw:
        for item in raw["output"]:
            if item.get("type") != "message" or item.get("role") != "assistant":
                continue
            for content in item.get("content", []):
                if content.get("type") == "output_text" and isinstance(content.get("text"), str):
                    return content["text"]

    content = raw.get("choices", [{}])[0].get("message", {}).get("content", "")
    if isinstance(content, list):
        return "".join(part.get("text", "") for part in content if isinstance(part, dict))
    return str(content)


def request_visual_summary(
    model: str,
    input_path: Path,
    video_url: str,
    chapter_count: int,
    fps: float,
    max_frames: int,
    max_pixels: int,
    timeout: float = 120.0,
) -> dict[str, Any]:
    config = build_api_config()
    prompt = build_prompt(chapter_count)
    if config["base_url"] == MEDIAKIT_BASE_URL:
        payload = build_chat_payload(
            model=model,
            video_url=video_url,
            prompt=prompt,
            fps=fps,
            max_frames=max_frames,
            max_pixels=max_pixels,
        )
        raw = _json_request(
            url=f"{config['base_url']}/chat/completions",
            api_key=config["api_key"],
            payload=payload,
            timeout=timeout,
        )
        upload_meta: dict[str, Any] | None = None
    else:
        upload_meta = None
        if video_url:
            payload = build_responses_payload(
                model=model,
                prompt=prompt,
                video_input={"video_url": video_url},
                fps=fps,
            )
        else:
            upload_meta = upload_video_file(
                input_path=input_path,
                fps=fps,
                api_config=config,
                timeout=timeout,
            )
            file_info = wait_for_file_processing(
                file_id=upload_meta["id"],
                api_config=config,
                timeout=timeout,
            )
            payload = build_responses_payload(
                model=model,
                prompt=prompt,
                video_input={"file_id": file_info["id"]},
                fps=fps,
            )
            upload_meta = file_info
        raw = _json_request(
            url=f"{config['base_url']}/responses",
            api_key=config["api_key"],
            payload=payload,
            timeout=timeout,
        )
    text = extract_text_from_response(raw)
    return {
        "payload": payload,
        "raw_response": raw,
        "text": text,
        "uploaded_file": upload_meta,
    }
