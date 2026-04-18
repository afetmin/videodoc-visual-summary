# Video To Visual Doc Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a Python CLI that turns one video plus one public video URL into a Markdown visual-summary document using Doubao ARK and local frame extraction.

**Architecture:** The CLI validates inputs, probes the local file with `ffprobe`, sends the public video URL to AI MediaKit/ARK for visual understanding, normalizes the returned JSON into a stable internal model, extracts the cover and chapter frames locally with `ffmpeg`, and renders a Markdown document with assets and metadata files.

**Tech Stack:** Python 3.11+, `pytest`, `ffmpeg`/`ffprobe`, standard library `argparse`, `dataclasses`, `json`, `subprocess`, and `httpx`.

---

### Task 1: Project Scaffold

**Files:**
- Create: `pyproject.toml`
- Create: `README.md`
- Create: `src/videodoc/__init__.py`
- Create: `src/videodoc/cli.py`
- Create: `tests/test_cli_smoke.py`

**Step 1: Write the failing test**

```python
from videodoc.cli import build_parser


def test_parser_accepts_visual_summary_mode():
    parser = build_parser()
    args = parser.parse_args(
        [
            "convert",
            "input.mp4",
            "--video-url",
            "https://example.com/video.mp4",
            "--model",
            "ep-test",
        ]
    )

    assert args.command == "convert"
    assert args.mode == "visual-summary"
    assert args.provider == "doubao-ark"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_cli_smoke.py -v`
Expected: FAIL with `ModuleNotFoundError` or missing `build_parser`

**Step 3: Write minimal implementation**

Create a package with a parser that supports:
- `convert`
- positional input path
- `--mode` default `visual-summary`
- `--provider` default `doubao-ark`
- `--video-url`
- `--model`

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_cli_smoke.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add pyproject.toml README.md src/videodoc/__init__.py src/videodoc/cli.py tests/test_cli_smoke.py
git commit -m "feat: scaffold videodoc cli"
```

If no git repo exists yet, skip the commit command.

### Task 2: Domain Models And Time Formatting

**Files:**
- Create: `src/videodoc/models.py`
- Create: `src/videodoc/timefmt.py`
- Create: `tests/test_models_and_timefmt.py`

**Step 1: Write the failing test**

```python
from videodoc.models import Chapter, VisualDocument
from videodoc.timefmt import format_timestamp


def test_format_timestamp_mm_ss():
    assert format_timestamp(38.4) == "00:38"


def test_visual_document_holds_chapters():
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

    assert doc.chapters[0].title == "c1"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_models_and_timefmt.py -v`
Expected: FAIL because files or symbols do not exist

**Step 3: Write minimal implementation**

Implement dataclasses for:
- `VideoAsset`
- `Chapter`
- `VisualDocument`

Implement timestamp formatting as `MM:SS` for first version.

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_models_and_timefmt.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/videodoc/models.py src/videodoc/timefmt.py tests/test_models_and_timefmt.py
git commit -m "feat: add document domain models"
```

If no git repo exists yet, skip the commit command.

### Task 3: JSON Normalization

**Files:**
- Create: `src/videodoc/normalize.py`
- Create: `tests/test_normalize.py`

**Step 1: Write the failing test**

```python
from videodoc.normalize import normalize_document


def test_normalize_document_repairs_cover_and_frame_range():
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

    assert doc.cover_sec == 10
    assert doc.chapters[0].frame_sec == 5
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_normalize.py -v`
Expected: FAIL because normalizer does not exist

**Step 3: Write minimal implementation**

Rules:
- Require title, overview, chapters
- Clamp `cover_sec` to video duration
- Clamp chapter time range to video duration
- If `frame_sec` falls outside chapter range, replace it with chapter midpoint

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_normalize.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/videodoc/normalize.py tests/test_normalize.py
git commit -m "feat: add response normalization"
```

If no git repo exists yet, skip the commit command.

### Task 4: Markdown Rendering

**Files:**
- Create: `src/videodoc/render_markdown.py`
- Create: `tests/test_render_markdown.py`

**Step 1: Write the failing test**

```python
from videodoc.models import Chapter, VisualDocument
from videodoc.render_markdown import render_markdown


def test_render_markdown_contains_cover_and_time_ranges():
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

    assert "# Video Title" in md
    assert "assets/cover.jpg" in md
    assert "**Time Range:** 00:00 - 00:38" in md
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_render_markdown.py -v`
Expected: FAIL because renderer does not exist

**Step 3: Write minimal implementation**

Render:
- title
- source block
- cover image
- overview section
- per chapter heading, image, time range, summary

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_render_markdown.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/videodoc/render_markdown.py tests/test_render_markdown.py
git commit -m "feat: add markdown renderer"
```

If no git repo exists yet, skip the commit command.

### Task 5: Local Media Commands

**Files:**
- Create: `src/videodoc/media.py`
- Create: `tests/test_media_commands.py`

**Step 1: Write the failing test**

```python
from pathlib import Path
from videodoc.media import build_frame_extract_command


def test_build_frame_extract_command_uses_ss_and_one_frame():
    cmd = build_frame_extract_command(
        input_path=Path("input.mp4"),
        output_path=Path("out.jpg"),
        second=12.5,
    )

    assert cmd[:4] == ["ffmpeg", "-y", "-ss", "12.5"]
    assert cmd[-2:] == ["-frames:v", "1"]
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_media_commands.py -v`
Expected: FAIL because helper does not exist

**Step 3: Write minimal implementation**

Implement helper functions to build:
- `ffprobe` command
- `ffmpeg` frame extraction command

Keep subprocess execution separate from command construction.

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_media_commands.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/videodoc/media.py tests/test_media_commands.py
git commit -m "feat: add media command helpers"
```

If no git repo exists yet, skip the commit command.

### Task 6: Doubao ARK Provider

**Files:**
- Create: `src/videodoc/providers/__init__.py`
- Create: `src/videodoc/providers/doubao_ark.py`
- Create: `tests/test_doubao_ark.py`

**Step 1: Write the failing test**

```python
from videodoc.providers.doubao_ark import build_chat_payload


def test_build_chat_payload_contains_video_url_options():
    payload = build_chat_payload(
        model="ep-test",
        video_url="https://example.com/video.mp4",
        prompt="Summarize",
        fps=1.0,
        max_frames=80,
        max_pixels=677376,
    )

    part = payload["messages"][0]["content"][1]["video_url"]

    assert payload["model"] == "ep-test"
    assert part["url"] == "https://example.com/video.mp4"
    assert part["fps"] == 1.0
    assert part["max_frames"] == 80
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_doubao_ark.py -v`
Expected: FAIL because provider does not exist

**Step 3: Write minimal implementation**

Implement:
- API key assembly from `ARK_API_KEY` and `MEDIAKIT_API_KEY`
- prompt builder for strict JSON output
- payload builder for `chat/completions`
- HTTP call wrapper using `httpx`

Do not add retries beyond a single request in first version.

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_doubao_ark.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/videodoc/providers/__init__.py src/videodoc/providers/doubao_ark.py tests/test_doubao_ark.py
git commit -m "feat: add doubao ark provider"
```

If no git repo exists yet, skip the commit command.

### Task 7: End-To-End CLI Assembly

**Files:**
- Modify: `src/videodoc/cli.py`
- Create: `tests/test_cli_validation.py`

**Step 1: Write the failing test**

```python
import pytest
from videodoc.cli import validate_args


def test_validate_args_requires_video_url():
    with pytest.raises(ValueError, match="video-url"):
        validate_args(
            input_path="input.mp4",
            video_url="",
            model="ep-test",
        )
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_cli_validation.py -v`
Expected: FAIL because validator does not exist

**Step 3: Write minimal implementation**

Wire the CLI to:
- parse args
- validate inputs
- call provider
- normalize response
- write metadata files
- render markdown

For this task, allow frame extraction to be behind a thin execution helper.

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_cli_validation.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/videodoc/cli.py tests/test_cli_validation.py
git commit -m "feat: assemble visual summary cli flow"
```

If no git repo exists yet, skip the commit command.

### Task 8: Fresh Verification

**Files:**
- No code changes required unless verification fails

**Step 1: Run the unit test suite**

Run: `pytest tests -v`
Expected: PASS with all tests green

**Step 2: Run a smoke help command**

Run: `PYTHONPATH=src python -m videodoc.cli --help`
Expected: exit 0 and usage output

**Step 3: Run a convert dry path if implemented**

Run: `PYTHONPATH=src python -m videodoc.cli convert sample.mp4 --video-url https://example.com/video.mp4 --model ep-test`
Expected: either successful validation path or a clear file-not-found error before any silent failure

**Step 4: Commit**

```bash
git add .
git commit -m "feat: complete first visual summary cli"
```

If no git repo exists yet, skip the commit command.
