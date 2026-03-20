"""Tests for cascade transcript fetcher."""

import pytest

from youtube_text_extractor.config import TranscriptConfig, TranscriptResult, TranscriptSegment
from youtube_text_extractor.errors import AllStrategiesExhaustedError, TranscriptNotFoundError
from youtube_text_extractor.transcript.base import ITranscriptStrategy
from youtube_text_extractor.transcript.cascade import CascadeTranscriptFetcher


class _SuccessStrategy(ITranscriptStrategy):
    async def fetch(self, video_id: str, config: TranscriptConfig) -> TranscriptResult:
        return TranscriptResult(
            video_id=video_id,
            language="en",
            segments=[TranscriptSegment(text="ok", start=0.0, duration=1.0)],
            strategy_used=self.name,
        )

    @property
    def name(self) -> str:
        return "success"


class _FailStrategy(ITranscriptStrategy):
    async def fetch(self, video_id: str, config: TranscriptConfig) -> TranscriptResult:
        raise TranscriptNotFoundError("nope")

    @property
    def name(self) -> str:
        return "fail"


class TestCascadeTranscriptFetcher:
    async def test_first_strategy_succeeds(self) -> None:
        cascade = CascadeTranscriptFetcher(strategies=[_SuccessStrategy()])
        result = await cascade.fetch("abc12345678", TranscriptConfig())
        assert result.strategy_used == "success"

    async def test_falls_through_to_second(self) -> None:
        cascade = CascadeTranscriptFetcher(strategies=[_FailStrategy(), _SuccessStrategy()])
        result = await cascade.fetch("abc12345678", TranscriptConfig())
        assert result.strategy_used == "success"

    async def test_all_fail_raises(self) -> None:
        cascade = CascadeTranscriptFetcher(strategies=[_FailStrategy(), _FailStrategy()])
        with pytest.raises(AllStrategiesExhaustedError) as exc_info:
            await cascade.fetch("abc12345678", TranscriptConfig())
        assert exc_info.value.video_id == "abc12345678"
        assert len(exc_info.value.errors) == 2

    async def test_strategy_filter(self) -> None:
        cascade = CascadeTranscriptFetcher(strategies=[_FailStrategy(), _SuccessStrategy()])
        config = TranscriptConfig(strategies=["success"])
        result = await cascade.fetch("abc12345678", config)
        assert result.strategy_used == "success"

    async def test_name(self) -> None:
        cascade = CascadeTranscriptFetcher(strategies=[])
        assert cascade.name == "cascade"
