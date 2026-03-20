"""Tier 1: youtube-transcript-api (fast, pure HTTP)."""

from __future__ import annotations

import asyncio
import logging
from typing import TYPE_CHECKING

from youtube_text_extractor.errors import (
    IpBlockedError,
    TranscriptDisabledError,
    TranscriptNotFoundError,
)
from youtube_text_extractor.transcript.base import ITranscriptStrategy

if TYPE_CHECKING:
    from youtube_text_extractor.config import TranscriptConfig, TranscriptResult

logger = logging.getLogger(__name__)


class YouTubeApiStrategy(ITranscriptStrategy):
    """Fetch transcript via youtube-transcript-api (pure HTTP, fastest)."""

    async def fetch(self, video_id: str, config: TranscriptConfig) -> TranscriptResult:

        return await asyncio.to_thread(self._fetch_sync, video_id, config)

    def _fetch_sync(self, video_id: str, config: TranscriptConfig) -> TranscriptResult:
        from youtube_transcript_api import YouTubeTranscriptApi

        from youtube_text_extractor.config import TranscriptResult, TranscriptSegment

        try:
            ytt_api = YouTubeTranscriptApi()
            transcript = ytt_api.fetch(video_id, languages=config.languages)
        except Exception as exc:
            err_str = str(exc).lower()
            if "disabled" in err_str:
                raise TranscriptDisabledError(f"Transcripts disabled for {video_id}") from exc
            if any(s in err_str for s in ("no transcript", "not found", "could not retrieve")):
                raise TranscriptNotFoundError(f"No transcript for {video_id}") from exc
            if "ip" in err_str or "blocked" in err_str or "too many" in err_str:
                raise IpBlockedError(f"IP blocked for {video_id}") from exc
            raise TranscriptNotFoundError(f"youtube-transcript-api failed: {exc}") from exc

        is_generated = getattr(transcript, "is_generated", False)
        language = config.languages[0] if config.languages else "en"

        # Extract snippets from the transcript
        segments = []
        for snippet in transcript:
            segments.append(
                TranscriptSegment(
                    text=snippet.text,
                    start=snippet.start,
                    duration=snippet.duration,
                )
            )

        return TranscriptResult(
            video_id=video_id,
            language=language,
            segments=segments,
            strategy_used=self.name,
            is_auto_generated=is_generated,
        )

    @property
    def name(self) -> str:
        return "youtube_api"
