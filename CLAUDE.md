# youtube_text_extractor

Extract text transcripts from YouTube videos. Cascading strategies from fast API to local Whisper.

## Quick Reference

```bash
just test              # Run all tests
just lint              # Ruff check
just fmt               # Ruff format
just check             # lint + fmt
just typecheck         # mypy
just fetch VIDEO_ID    # Fetch transcript
just search "query"    # Search YouTube
```

## Architecture

- `src/youtube_text_extractor/` — Python package (src layout)
- `src/youtube_text_extractor/transcript/` — Strategy pattern: base ABC → individual strategies → cascade
- `openclaw/` — OpenClaw skill wrappers (deploy to `~/.openclaw/skills/youtube-text-extractor/`)
- `tests/` — Mirrors src structure

## Cascade Order

1. `youtube_api` — youtube-transcript-api (pure HTTP, ~1s)
2. `ytdlp` — yt-dlp subtitle download (~5s)
3. `browser` — Playwright + tubetranscript.com (~30s, optional)
4. `whisper` — yt-dlp audio + faster-whisper (~60s+, optional, small int8 on CPU)

## Conventions

- Python 3.11+, ruff for lint/format, mypy strict
- async public API (`get_transcript()`), sync search (`search_videos()`)
- All strategies run sync code in `asyncio.to_thread()`
- Optional deps: `playwright` (browser strategy), `faster-whisper` (whisper strategy)
- Tests mock external deps; browser/whisper tests skip if not installed
