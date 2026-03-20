"""Cascade transcript fetcher — tries strategies in order, returns first success."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from youtube_text_extractor.errors import AllStrategiesExhaustedError
from youtube_text_extractor.transcript.base import ITranscriptStrategy

if TYPE_CHECKING:
    from youtube_text_extractor.config import TranscriptConfig, TranscriptResult

logger = logging.getLogger(__name__)


class CascadeTranscriptFetcher(ITranscriptStrategy):
    """Tries strategies in priority order, returns the first successful result.

    Default cascade: youtube-transcript-api → yt-dlp → browser → whisper.
    Strategies whose underlying library is not installed are silently skipped.
    """

    def __init__(self, strategies: list[ITranscriptStrategy] | None = None) -> None:
        self._strategies = strategies if strategies is not None else self._default_strategies()

    @staticmethod
    def _default_strategies() -> list[ITranscriptStrategy]:
        """Build default strategy list, skipping unavailable libraries."""
        strategies: list[ITranscriptStrategy] = []

        try:
            from youtube_text_extractor.transcript.youtube_api import YouTubeApiStrategy

            strategies.append(YouTubeApiStrategy())
        except ImportError:
            pass

        try:
            from youtube_text_extractor.transcript.ytdlp import YtDlpStrategy

            strategies.append(YtDlpStrategy())
        except ImportError:
            pass

        try:
            from youtube_text_extractor.transcript.browser import BrowserStrategy

            strategies.append(BrowserStrategy())
        except ImportError:
            pass

        try:
            from youtube_text_extractor.transcript.whisper_strategy import WhisperStrategy

            strategies.append(WhisperStrategy())
        except ImportError:
            pass

        return strategies

    async def fetch(self, video_id: str, config: TranscriptConfig) -> TranscriptResult:
        """Try each strategy in order; return the first successful result."""
        strategies = self._strategies
        if config.strategies:
            allowed = set(config.strategies)
            strategies = [s for s in strategies if s.name in allowed]

        errors: list[tuple[str, Exception]] = []
        for strategy in strategies:
            try:
                result = await strategy.fetch(video_id, config)
                logger.debug(
                    "Strategy %s succeeded for %s (%d segments)",
                    strategy.name,
                    video_id,
                    len(result.segments),
                )
                return result
            except Exception as exc:
                logger.debug("Strategy %s failed for %s: %s", strategy.name, video_id, exc)
                errors.append((strategy.name, exc))
                continue

        raise AllStrategiesExhaustedError(video_id, errors)

    @property
    def name(self) -> str:
        return "cascade"

    async def close(self) -> None:
        """Close any strategies that hold resources."""
        for strategy in self._strategies:
            if hasattr(strategy, "close"):
                try:
                    await strategy.close()
                except Exception:
                    logger.debug("Failed to close strategy %s", strategy.name)
