"""Tier 4: yt-dlp audio download + faster-whisper local transcription."""

from __future__ import annotations

import asyncio
import logging
import subprocess
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from youtube_text_extractor.errors import WhisperError
from youtube_text_extractor.transcript.base import ITranscriptStrategy

if TYPE_CHECKING:
    from youtube_text_extractor.config import TranscriptConfig, TranscriptResult

logger = logging.getLogger(__name__)

WHISPER_MODEL = "small"


class WhisperStrategy(ITranscriptStrategy):
    """Transcribe via yt-dlp audio download + faster-whisper."""

    def __init__(self) -> None:
        import faster_whisper  # noqa: F401

    async def fetch(self, video_id: str, config: TranscriptConfig) -> TranscriptResult:
        return await asyncio.to_thread(self._fetch_sync, video_id, config)

    def _fetch_sync(self, video_id: str, config: TranscriptConfig) -> TranscriptResult:
        from faster_whisper import WhisperModel

        from youtube_text_extractor.config import TranscriptResult, TranscriptSegment

        url = f"https://www.youtube.com/watch?v={video_id}"

        with tempfile.TemporaryDirectory() as tmpdir:
            audio_path = Path(tmpdir) / "audio.m4a"

            # Download audio with yt-dlp
            cmd = [
                "yt-dlp",
                "--extract-audio",
                "--audio-format",
                "m4a",
                "--output",
                str(audio_path),
                url,
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=config.timeout)
            if result.returncode != 0 or not audio_path.exists():
                # yt-dlp may use different extension
                audio_files = list(Path(tmpdir).glob("audio.*"))
                if not audio_files:
                    raise WhisperError(
                        f"Failed to download audio for {video_id}: {result.stderr[:200]}"
                    )
                audio_path = audio_files[0]

            # Transcribe with faster-whisper (int8 keeps RAM ~1GB on CPU-only hosts)
            logger.info("Running Whisper transcription for %s...", video_id)
            language = config.languages[0] if config.languages else None
            model = WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8")
            whisper_segments, info = model.transcribe(
                str(audio_path),
                language=language,
                beam_size=5,
            )

            segments = [
                TranscriptSegment(
                    text=seg.text.strip(),
                    start=seg.start,
                    duration=seg.end - seg.start,
                )
                for seg in whisper_segments
                if seg.text.strip()
            ]

            if not segments:
                raise WhisperError(f"Whisper produced no segments for {video_id}")

            detected_lang = info.language or language or "en"

            return TranscriptResult(
                video_id=video_id,
                language=detected_lang,
                segments=segments,
                strategy_used=self.name,
                is_auto_generated=True,
            )

    @property
    def name(self) -> str:
        return "whisper"
