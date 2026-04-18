# Video To Visual Doc Design

**Date:** 2026-04-18
**Status:** Approved
**Owner:** Codex

## Goal

Build a Python CLI that converts a video into a Markdown visual-summary document.
The first version uses Doubao ARK via AI MediaKit video understanding, then uses local `ffmpeg` to extract cover and chapter frames.

## Scope

### In

- Local CLI command
- Markdown output
- Visual-summary mode only
- Doubao ARK provider only
- Public video URL input for AI MediaKit
- Chapter summary, overview, cover time, chapter image times
- Local frame extraction with `ffmpeg`

### Out

- Subtitle extraction
- Audio understanding
- HTML or PDF export
- Web UI
- Multiple providers

## Product Shape

Command shape:

```bash
videodoc convert input.mp4 \
  --mode visual-summary \
  --provider doubao-ark \
  --model <ark_model_id>
```

Optional URL form for AI MediaKit:

```bash
videodoc convert input.mp4 \
  --mode visual-summary \
  --provider doubao-ark \
  --video-url https://public.example.com/video.mp4 \
  --model <ark_model_id>
```

Output shape:

```text
out/report/
  document.md
  assets/
    cover.jpg
    chapter-01.jpg
    chapter-02.jpg
  meta/
    input.json
    ark-response.json
    normalized.json
    run.json
```

## Core Flow

```text
input video
  -> ffprobe metadata
  -> doubao ark understand by public video URL
  -> normalize JSON result
  -> ffmpeg extract cover and chapter frames
  -> render Markdown
```

## ARK Integration

Use either pure ARK Responses/File APIs or AI MediaKit Chat API, depending on configured credentials.

- Pure ARK:
  - `base_url`: `https://ark.cn-beijing.volces.com/api/v3`
  - `api_key`: `<ARK_API_KEY>`
  - local file path: `Files API -> wait for processing -> Responses API`
  - public URL: `Responses API`
- AI MediaKit:
  - `base_url`: `https://amk-ark.cn-beijing.volces.com/api/v1`
  - `api_key`: `<ARK_API_KEY>/<MEDIAKIT_API_KEY>`
  - public URL: `Chat API`
- message content includes:
  - `{"type":"text","text":"..."}`
  - `{"type":"video_url","video_url":{"url":"...","fps":...,"max_frames":...,"max_pixels":...}}`
  - or pure ARK Responses API items:
    - `{"type":"input_video","file_id":"file-..."}`
    - `{"type":"input_video","video_url":"https://..."}` or `data:video/...;base64,...`
    - `{"type":"input_text","text":"..."}`

Relevant constraints from the official docs:

- URL input supports videos up to 5 GB
- The service performs frame sampling internally
- It does not understand audio content
- Time reasoning comes from timestamp plus image sequences
- Pure ARK local mode now uses Files API by default, which matches the official recommended pattern in the current documentation.
- Base64 input remains available as a smaller-file fallback capability because the official documentation also states that base64 video input is supported for both Responses API and Chat API.

## Internal Data Model

```python
@dataclass
class VideoAsset:
    source_path: str
    public_url: str
    duration_sec: float
    width: int
    height: int


@dataclass
class Chapter:
    title: str
    start_sec: float
    end_sec: float
    summary: str
    frame_sec: float


@dataclass
class VisualDocument:
    title: str
    overview: str
    cover_sec: float
    chapters: list[Chapter]
```

## Required Model Output

The model is instructed to return strict JSON only:

```json
{
  "title": "Video title",
  "overview": "Short overview",
  "cover_sec": 12.5,
  "chapters": [
    {
      "title": "Chapter title",
      "start_sec": 0.0,
      "end_sec": 38.0,
      "summary": "What happens in this section",
      "frame_sec": 16.0
    }
  ]
}
```

## Markdown Shape

```md
# Video Title

> Source: input.mp4
> Mode: visual-summary
> Generated: 2026-04-18

![Cover](assets/cover.jpg)

## Overview

Overall summary text.

## Chapter 1: Opening

![Chapter Image](assets/chapter-01.jpg)

**Time Range:** 00:00 - 00:38

Chapter summary text.
```

## Error Handling

- Fail fast on missing file, missing URL, missing API keys, or missing `ffmpeg`/`ffprobe`
- Validate JSON response before rendering
- Clamp or repair invalid timestamps where safe
- Skip a single chapter image if extraction fails, but record it in `meta/run.json`
- Fail the job if the entire visual structure is unusable

## Verification Strategy

- Unit tests for JSON normalization and Markdown rendering
- Unit tests for CLI argument validation
- Mocked provider tests for ARK client behavior
- Fresh CLI test run before completion

## Notes

- No git repository existed in `/Users/ranxiu/Desktop` when this work started, so the design document is written without a commit step.
