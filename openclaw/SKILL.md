---
name: youtube-text-extractor
description: |
  Extract text transcripts from YouTube videos for LLM processing.
  Use when: user shares YouTube URL, asks to transcribe video, needs video content as text.
  Use when: feeding video content to summarizers or other LLM tools.
  Triggers: YouTube URL in message, "transcript", "transcribe", "video text",
  "what does this video say", "summarize video", "get text from video"
---

# YouTube Text Extractor

Extract transcripts from YouTube videos as plain text for LLM consumption.

## Commands

### Fetch transcript
```bash
python3 {baseDir}/scripts/fetch_transcript.py <VIDEO_ID_OR_URL>
python3 {baseDir}/scripts/fetch_transcript.py <VIDEO_ID_OR_URL> --lang ru en
python3 {baseDir}/scripts/fetch_transcript.py <VIDEO_ID_OR_URL> --json
python3 {baseDir}/scripts/fetch_transcript.py <VIDEO_ID_OR_URL> --timestamps
```

### Search videos
```bash
python3 {baseDir}/scripts/search_videos.py "query" --limit 5
```

## Workflows

### 1. Single Video — user provides YouTube URL

1. Extract video ID from URL
2. Run `fetch_transcript.py <ID>`
3. If user asked a question — answer using transcript
4. If user asked to summarize — produce summary (see format below)

### 2. Topic Research — user asks to find/research a topic

1. Run `search_videos.py "query"` (use `--limit 3` for broad topics, `--limit 5-10` for specific)
2. Show user the found videos, ask which to transcribe (or transcribe all if user said "research")
3. Run `fetch_transcript.py` for each selected video
4. Summarize and synthesize across all transcripts

### 3. Summarize — applies after any transcript fetch

Produce summary in this format:

```
## Summary: [topic or video title]

### Key Points
- ...

### Practical Recommendations
- ...

### Disagreements Between Sources
- ... (only if multiple videos with conflicting advice)

### Sources
- [video title](https://youtube.com/watch?v=ID) — brief description
```

## Notes

- The package uses a cascade of strategies (youtube-transcript-api -> yt-dlp -> Playwright -> Whisper)
- First two strategies are fast (~1-5 sec), browser takes ~30 sec, Whisper ~60 sec+
- Output is plain text to stdout — consume directly
- Use `--json` for structured output with timestamps
