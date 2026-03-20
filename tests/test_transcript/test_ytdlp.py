"""Tests for yt-dlp strategy."""

import json

from youtube_text_extractor.transcript.ytdlp import YtDlpStrategy


class TestYtDlpStrategy:
    def test_name(self) -> None:
        strategy = YtDlpStrategy()
        assert strategy.name == "ytdlp"

    def test_parse_json3(self) -> None:
        json3_content = json.dumps(
            {
                "events": [
                    {
                        "tStartMs": 0,
                        "dDurationMs": 2000,
                        "segs": [{"utf8": "Hello world"}],
                    },
                    {
                        "tStartMs": 2000,
                        "dDurationMs": 3000,
                        "segs": [{"utf8": "Second line"}],
                    },
                ]
            }
        )
        segments = YtDlpStrategy._parse_json3(json3_content)
        assert len(segments) == 2
        assert segments[0].text == "Hello world"
        assert segments[0].start == 0.0
        assert segments[1].start == 2.0

    def test_parse_vtt(self) -> None:
        vtt_content = """WEBVTT

00:00:01.000 --> 00:00:04.000
Hello world

00:00:04.000 --> 00:00:07.000
Second line
"""
        segments = YtDlpStrategy._parse_vtt(vtt_content)
        assert len(segments) == 2
        assert segments[0].text == "Hello world"
        assert segments[0].start == 1.0
        assert segments[1].text == "Second line"
