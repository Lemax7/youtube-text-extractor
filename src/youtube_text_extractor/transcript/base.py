"""Abstract base class for transcript strategies."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from youtube_text_extractor.config import TranscriptConfig, TranscriptResult


class ITranscriptStrategy(ABC):
    """Interface for transcript fetching strategies."""

    @abstractmethod
    async def fetch(self, video_id: str, config: TranscriptConfig) -> TranscriptResult:
        """Fetch transcript for the given video.

        Raises TranscriptError on failure.
        """
        ...

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable strategy name."""
        ...
