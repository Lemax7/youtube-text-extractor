"""Tier 4: yt-dlp audio download + openai-whisper local transcription."""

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


class WhisperStrategy(ITranscriptStrategy):
    """Transcribe via yt-dlp audio download + openai-whisper."""

    def __init__(self) -> None:
        import whisper  # noqa: F401

    async def fetch(self, video_id: str, config: TranscriptConfig) -> TranscriptResult:
        return await asyncio.to_thread(self._fetch_sync, video_id, config)

    def _fetch_sync(self, video_id: str, config: TranscriptConfig) -> TranscriptResult:
        import whisper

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

            # Transcribe with Whisper
            logger.info("Running Whisper transcription for %s...", video_id)
            language = config.languages[0] if config.languages else None
            model = whisper.load_model("base")
            whisper_result = model.transcribe(
                str(audio_path),
                language=language,
            )

            segments = [
                TranscriptSegment(
                    text=seg["text"].strip(),
                    start=seg["start"],
                    duration=seg["end"] - seg["start"],
                )
                for seg in whisper_result.get("segments", [])
                if seg.get("text", "").strip()
            ]

            if not segments:
                raise WhisperError(f"Whisper produced no segments for {video_id}")

            detected_lang = whisper_result.get("language", language or "en")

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
