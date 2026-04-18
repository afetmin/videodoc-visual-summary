# videodoc-visual-summary

Python CLI for generating Markdown visual-summary documents from videos.

## Usage

Pure ARK with a local video file:

```bash
export ARK_API_KEY="your-ark-api-key"
PYTHONPATH=src python3 -m videodoc.cli convert /path/to/input.mp4 \
  --model doubao-seed-2-0-lite-260215
```

AI MediaKit with a public video URL:

```bash
export ARK_API_KEY="your-ark-api-key"
export MEDIAKIT_API_KEY="your-mediakit-api-key"
PYTHONPATH=src python3 -m videodoc.cli convert /path/to/input.mp4 \
  --video-url "https://public.example.com/video.mp4" \
  --model doubao-seed-2-0-lite-260215
```

Notes:

- Pure ARK local mode now follows the official recommended path: `Files API -> wait for processing -> Responses API`.
- The code still includes a base64 helper for smaller files, but local CLI conversion prefers `Files API`.
- AI MediaKit mode still requires a public URL.
