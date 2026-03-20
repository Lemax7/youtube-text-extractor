"""youtube_text_extractor — extract text transcripts from YouTube videos."""

from __future__ import annotations

import json
import subprocess
from typing import TYPE_CHECKING

__version__ = "0.1.0"

from youtube_text_extractor.config import (
    TranscriptConfig,
    TranscriptResult,
    TranscriptSegment,
    VideoInfo,
)
from youtube_text_extractor.errors import (
    AllStrategiesExhaustedError,
    ConfigError,
    InvalidVideoIdError,
    SearchError,
    TranscriptError,
    YouTubeTextExtractorError,
)
from youtube_text_extractor.log import setup_logging
from youtube_text_extractor.utils import extract_video_id

if TYPE_CHECKING:
    pass

__all__ = [
    "__version__",
    "AllStrategiesExhaustedError",
    "ConfigError",
    "InvalidVideoIdError",
    "SearchError",
    "TranscriptConfig",
    "TranscriptError",
    "TranscriptResult",
    "TranscriptSegment",
    "VideoInfo",
    "YouTubeTextExtractorError",
    "extract_video_id",
    "get_transcript",
    "search_videos",
    "setup_logging",
]


async def get_transcript(
    source: str,
    config: TranscriptConfig | None = None,
) -> TranscriptResult:
    """Fetch transcript for a YouTube video.

    Args:
        source: YouTube video URL or bare video ID.
        config: Optional configuration. Uses defaults if not provided.

    Returns:
        TranscriptResult with segments and metadata.
    """
    from youtube_text_extractor.transcript.cascade import CascadeTranscriptFetcher

    video_id = extract_video_id(source)
    cfg = config or TranscriptConfig()

    if cfg.debug:
        setup_logging(debug=True)

    fetcher = CascadeTranscriptFetcher()
    try:
        return await fetcher.fetch(video_id, cfg)
    finally:
        await fetcher.close()


def search_videos(query: str, *, limit: int = 5) -> list[VideoInfo]:
    """Search YouTube for videos matching query.

    Uses yt-dlp under the hood.

    Args:
        query: Search query string.
        limit: Maximum number of results (default 5).

    Returns:
        List of VideoInfo results.
    """
    cmd = [
        "yt-dlp",
        f"ytsearch{limit}:{query}",
        "--dump-json",
        "--no-download",
        "--flat-playlist",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if result.returncode != 0:
        raise SearchError(f"yt-dlp search failed: {result.stderr[:200]}")

    videos: list[VideoInfo] = []
    for line in result.stdout.strip().split("\n"):
        if not line:
            continue
        data = json.loads(line)
        videos.append(
            VideoInfo(
                video_id=data.get("id", ""),
                title=data.get("title", "No title"),
                duration=int(data["duration"]) if data.get("duration") else None,
                channel=data.get("channel") or data.get("uploader"),
            )
        )

    return videos
