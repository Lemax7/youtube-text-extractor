"""Tests for browser strategy."""

import pytest


class TestBrowserStrategy:
    def test_import_check(self) -> None:
        """BrowserStrategy requires playwright to be importable."""
        try:
            from youtube_text_extractor.transcript.browser import BrowserStrategy

            strategy = BrowserStrategy()
            assert strategy.name == "browser"
        except ImportError:
            pytest.skip("playwright not installed")
