"""Tests for CLI."""

import subprocess
import sys


class TestCli:
    def test_help_flag(self) -> None:
        result = subprocess.run(
            [sys.executable, "-m", "youtube_text_extractor", "--help"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert "youtube-text-extractor" in result.stdout

    def test_no_args_exits(self) -> None:
        result = subprocess.run(
            [sys.executable, "-m", "youtube_text_extractor"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 1
