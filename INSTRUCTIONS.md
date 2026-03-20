# youtube_text_extractor

Extract text transcripts from YouTube videos for LLM processing.

## Installation

```bash
# Core (youtube-transcript-api + yt-dlp)
pip install -e .

# With browser fallback (Playwright)
pip install -e ".[browser]"

# With Whisper transcription
pip install -e ".[whisper]"

# Everything
pip install -e ".[all]"

# Development
pip install -e ".[dev]"
```

## Library Usage

### Fetch transcript

```python
import asyncio
from youtube_text_extractor import get_transcript, TranscriptConfig

# Simple — uses all defaults
result = asyncio.run(get_transcript("dQw4w9WgXcQ"))
print(result.text)

# With config
config = TranscriptConfig(languages=["ru", "en"], timeout=120)
result = asyncio.run(get_transcript("https://youtube.com/watch?v=dQw4w9WgXcQ", config=config))

# Output formats
result.text                          # Plain text
result.to_text(timestamps=True)      # [MM:SS] prefixed lines
result.to_json()                     # JSON with segments and metadata
```

### Search videos

```python
from youtube_text_extractor import search_videos

videos = search_videos("python tutorial", limit=5)
for v in videos:
    print(f"{v.video_id} | {v.title} ({v.duration}s)")
```

### Dataclasses

- `TranscriptSegment(text, start, duration)` — frozen, single caption segment
- `TranscriptResult(video_id, language, segments, strategy_used, is_auto_generated)` — with `.text`, `.to_json()`, `.to_text()`
- `TranscriptConfig(languages, timeout, strategies, prefer_manual, debug)` — configuration
- `VideoInfo(video_id, title, duration, channel)` — search result

### Exception hierarchy

```
YouTubeTextExtractorError
├── ConfigError
│   └── InvalidVideoIdError
├── TranscriptError
│   ├── TranscriptNotFoundError
│   ├── TranscriptDisabledError
│   └── AllStrategiesExhaustedError
├── NetworkError
│   └── IpBlockedError
├── SearchError
└── WhisperError
```

## CLI Usage

```bash
# Fetch transcript
youtube-text-extractor dQw4w9WgXcQ
youtube-text-extractor "https://youtube.com/watch?v=..." -l ru en
youtube-text-extractor VIDEO_ID -f json -o out.json
youtube-text-extractor VIDEO_ID --timestamps
youtube-text-extractor VIDEO_ID -s youtube_api ytdlp  # only specific strategies

# Search
youtube-text-extractor --search "query" --limit 5

# Module execution
python -m youtube_text_extractor dQw4w9WgXcQ
```

## OpenClaw Skill

The `openclaw/` directory contains wrapper scripts for OpenClaw agent integration.

Deploy by symlinking or copying to `~/.openclaw/skills/youtube-text-extractor/`:

```bash
ln -s $(pwd)/openclaw ~/.openclaw/skills/youtube-text-extractor
```

Scripts:
```bash
python3 {baseDir}/scripts/fetch_transcript.py <VIDEO_ID_OR_URL> [--lang ru en] [--json] [--timestamps]
python3 {baseDir}/scripts/search_videos.py "query" [--limit 5]
```

## Claude Code Skill

The `~/.claude/skills/youtube-researcher/` skill uses this package.

Scripts import from `youtube_text_extractor` and output plain text to stdout, compatible with Claude Code's skill system.

## Cascade Strategies

| Tier | Strategy | Speed | Dependencies | When it fails |
|------|----------|-------|--------------|---------------|
| 1 | youtube-transcript-api | ~1s | core | No captions, IP blocked |
| 2 | yt-dlp subtitles | ~5s | core | No captions available |
| 3 | Playwright + tubetranscript.com | ~30s | `[browser]` | Site down, not installed |
| 4 | Whisper local transcription | ~60s+ | `[whisper]` | Not installed, audio issues |

Strategies are tried in order. First success wins. Use `TranscriptConfig(strategies=["youtube_api"])` or CLI `-s youtube_api` to restrict.
