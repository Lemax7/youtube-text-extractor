"""Tests for config dataclasses."""

from youtube_text_extractor.config import (
    TranscriptConfig,
    TranscriptResult,
    TranscriptSegment,
    VideoInfo,
)


class TestTranscriptSegment:
    def test_frozen(self) -> None:
        seg = TranscriptSegment(text="hello", start=0.0, duration=1.0)
        assert seg.text == "hello"

    def test_fields(self) -> None:
        seg = TranscriptSegment(text="hello", start=1.5, duration=2.0)
        assert seg.start == 1.5
        assert seg.duration == 2.0


class TestTranscriptResult:
    def _make_result(self) -> TranscriptResult:
        return TranscriptResult(
            video_id="dQw4w9WgXcQ",
            language="en",
            segments=[
                TranscriptSegment(text="Hello world", start=0.0, duration=2.0),
                TranscriptSegment(text="Second line", start=2.0, duration=3.0),
            ],
            strategy_used="youtube_api",
        )

    def test_text(self) -> None:
        result = self._make_result()
        assert result.text == "Hello world Second line"

    def test_to_text_no_timestamps(self) -> None:
        result = self._make_result()
        assert result.to_text() == "Hello world Second line"

    def test_to_text_with_timestamps(self) -> None:
        result = self._make_result()
        text = result.to_text(timestamps=True)
        assert "[00:00] Hello world" in text
        assert "[00:02] Second line" in text

    def test_to_json(self) -> None:
        import json

        result = self._make_result()
        data = json.loads(result.to_json())
        assert data["video_id"] == "dQw4w9WgXcQ"
        assert len(data["segments"]) == 2


class TestTranscriptConfig:
    def test_defaults(self) -> None:
        config = TranscriptConfig()
        assert config.languages == ["en"]
        assert config.timeout == 120
        assert config.strategies is None
        assert config.prefer_manual is True
        assert config.debug is False


class TestVideoInfo:
    def test_frozen(self) -> None:
        info = VideoInfo(video_id="abc12345678", title="Test")
        assert info.video_id == "abc12345678"
        assert info.duration is None
        assert info.channel is None
