"""Tests for whisper strategy."""

import pytest


class TestWhisperStrategy:
    def test_import_check(self) -> None:
        """WhisperStrategy requires faster-whisper to be importable."""
        try:
            from youtube_text_extractor.transcript.whisper_strategy import WhisperStrategy

            strategy = WhisperStrategy()
            assert strategy.name == "whisper"
        except ImportError:
            pytest.skip("faster-whisper not installed")
