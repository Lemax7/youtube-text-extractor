"""Tests for youtube-transcript-api strategy."""

from unittest.mock import patch

from youtube_text_extractor.config import TranscriptConfig, TranscriptResult, TranscriptSegment
from youtube_text_extractor.transcript.youtube_api import YouTubeApiStrategy


class TestYouTubeApiStrategy:
    async def test_name(self) -> None:
        strategy = YouTubeApiStrategy()
        assert strategy.name == "youtube_api"

    async def test_fetch_success(self) -> None:
        mock_result = TranscriptResult(
            video_id="test123test1",
            language="en",
            segments=[TranscriptSegment(text="Hello", start=0.0, duration=1.0)],
            strategy_used="youtube_api",
        )

        with patch.object(YouTubeApiStrategy, "_fetch_sync", return_value=mock_result):
            strategy = YouTubeApiStrategy()
            result = await strategy.fetch("test123test1", TranscriptConfig())
            assert result.video_id == "test123test1"
            assert len(result.segments) == 1
            assert result.segments[0].text == "Hello"
