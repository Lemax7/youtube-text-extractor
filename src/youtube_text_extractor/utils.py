"""Utility helpers."""

from __future__ import annotations

import re

from youtube_text_extractor.errors import InvalidVideoIdError

_VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")

_URL_PATTERNS: list[re.Pattern[str]] = [
    re.compile(
        r"(?:youtube\.com/watch\?.*?v=|youtube\.com/shorts/|youtu\.be/|youtube\.com/embed/|m\.youtube\.com/watch\?.*?v=)([A-Za-z0-9_-]{11})"
    ),
]


def extract_video_id(source: str) -> str:
    """Extract an 11-character YouTube video ID from a URL or bare ID.

    Supports: bare ID, youtube.com/watch?v=, youtu.be/, youtube.com/shorts/,
    youtube.com/embed/, m.youtube.com/watch?v=
    """
    source = source.strip()

    # Bare video ID
    if _VIDEO_ID_RE.match(source):
        return source

    # Try URL patterns
    for pattern in _URL_PATTERNS:
        m = pattern.search(source)
        if m:
            return m.group(1)

    raise InvalidVideoIdError(f"Cannot extract video ID from: {source}")
