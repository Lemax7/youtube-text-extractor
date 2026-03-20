"""Tier 2: yt-dlp subtitle extraction."""

from __future__ import annotations

import asyncio
import json
import logging
import tempfile
from pathlib import Path

from youtube_text_extractor.config import TranscriptConfig, TranscriptResult, TranscriptSegment
from youtube_text_extractor.errors import TranscriptNotFoundError
from youtube_text_extractor.transcript.base import ITranscriptStrategy

logger = logging.getLogger(__name__)


class YtDlpStrategy(ITranscriptStrategy):
    """Fetch subtitles via yt-dlp (downloads subtitle file, parses json3/vtt)."""

    async def fetch(self, video_id: str, config: TranscriptConfig) -> TranscriptResult:
        return await asyncio.to_thread(self._fetch_sync, video_id, config)

    def _fetch_sync(self, video_id: str, config: TranscriptConfig) -> TranscriptResult:
        import subprocess

        url = f"https://www.youtube.com/watch?v={video_id}"
        lang_str = ",".join(config.languages) if config.languages else "en"

        with tempfile.TemporaryDirectory() as tmpdir:
            output_template = str(Path(tmpdir) / "%(id)s.%(ext)s")

            # Try manual subtitles first, then auto
            for sub_flag in (["--write-sub"], ["--write-auto-sub"]):
                cmd = [
                    "yt-dlp",
                    "--skip-download",
                    *sub_flag,
                    "--sub-lang",
                    lang_str,
                    "--sub-format",
                    "json3",
                    "--output",
                    output_template,
                    url,
                ]
                subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=config.timeout,
                )

                # Find the subtitle file
                sub_files = list(Path(tmpdir).glob("*.json3"))
                if not sub_files:
                    # Try vtt fallback
                    cmd_vtt = [
                        "yt-dlp",
                        "--skip-download",
                        *sub_flag,
                        "--sub-lang",
                        lang_str,
                        "--sub-format",
                        "vtt",
                        "--output",
                        output_template,
                        url,
                    ]
                    subprocess.run(cmd_vtt, capture_output=True, text=True, timeout=config.timeout)
                    sub_files = list(Path(tmpdir).glob("*.vtt"))

                if sub_files:
                    sub_file = sub_files[0]
                    is_auto = "--write-auto-sub" in sub_flag
                    segments = self._parse_subtitle_file(sub_file)
                    if segments:
                        detected_lang = config.languages[0] if config.languages else "en"
                        return TranscriptResult(
                            video_id=video_id,
                            language=detected_lang,
                            segments=segments,
                            strategy_used=self.name,
                            is_auto_generated=is_auto,
                        )

            raise TranscriptNotFoundError(f"yt-dlp found no subtitles for {video_id}")

    @staticmethod
    def _parse_subtitle_file(path: Path) -> list[TranscriptSegment]:
        """Parse json3 or vtt subtitle file into segments."""
        content = path.read_text(encoding="utf-8")

        if path.suffix == ".json3":
            return YtDlpStrategy._parse_json3(content)
        if path.suffix == ".vtt":
            return YtDlpStrategy._parse_vtt(content)
        return []

    @staticmethod
    def _parse_json3(content: str) -> list[TranscriptSegment]:
        data = json.loads(content)
        segments: list[TranscriptSegment] = []
        for event in data.get("events", []):
            segs = event.get("segs")
            if not segs:
                continue
            text = "".join(s.get("utf8", "") for s in segs).strip()
            if not text or text == "\n":
                continue
            start_ms = event.get("tStartMs", 0)
            duration_ms = event.get("dDurationMs", 0)
            segments.append(
                TranscriptSegment(
                    text=text,
                    start=start_ms / 1000.0,
                    duration=duration_ms / 1000.0,
                )
            )
        return segments

    @staticmethod
    def _parse_vtt(content: str) -> list[TranscriptSegment]:
        """Minimal VTT parser."""
        import re

        segments: list[TranscriptSegment] = []
        # Match timestamp lines: 00:00:01.000 --> 00:00:04.000
        pattern = re.compile(
            r"(\d{2}):(\d{2}):(\d{2})\.(\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})\.(\d{3})"
        )

        blocks = content.split("\n\n")
        for block in blocks:
            lines = block.strip().split("\n")
            for i, line in enumerate(lines):
                m = pattern.match(line)
                if m:
                    g = [int(m.group(k)) for k in range(1, 9)]
                    h1, m1, s1, ms1 = g[0], g[1], g[2], g[3]
                    h2, m2, s2, ms2 = g[4], g[5], g[6], g[7]
                    start = h1 * 3600 + m1 * 60 + s1 + ms1 / 1000.0
                    end = h2 * 3600 + m2 * 60 + s2 + ms2 / 1000.0
                    text_lines = lines[i + 1 :]
                    text = " ".join(
                        ln.strip() for ln in text_lines if ln.strip() and not ln.strip().isdigit()
                    )
                    # Remove VTT tags
                    text = re.sub(r"<[^>]+>", "", text)
                    if text:
                        segments.append(
                            TranscriptSegment(
                                text=text,
                                start=start,
                                duration=end - start,
                            )
                        )
                    break
        return segments

    @property
    def name(self) -> str:
        return "ytdlp"
