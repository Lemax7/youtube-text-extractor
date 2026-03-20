"""Configuration and result dataclasses."""

from __future__ import annotations

import json
from dataclasses import dataclass, field


@dataclass(frozen=True)
class TranscriptSegment:
    """A single caption segment."""

    text: str
    start: float
    duration: float


@dataclass
class TranscriptResult:
    """Result of a transcript fetch."""

    video_id: str
    language: str
    segments: list[TranscriptSegment]
    strategy_used: str
    is_auto_generated: bool = False

    @property
    def text(self) -> str:
        """Plain concatenated text."""
        return " ".join(seg.text for seg in self.segments)

    def to_text(self, *, timestamps: bool = False) -> str:
        """Format as readable text, optionally with timestamps."""
        if not timestamps:
            return self.text
        lines: list[str] = []
        for seg in self.segments:
            minutes, seconds = divmod(int(seg.start), 60)
            lines.append(f"[{minutes:02d}:{seconds:02d}] {seg.text}")
        return "\n".join(lines)

    def to_json(self) -> str:
        """Serialize to JSON string."""
        return json.dumps(
            {
                "video_id": self.video_id,
                "language": self.language,
                "strategy_used": self.strategy_used,
                "is_auto_generated": self.is_auto_generated,
                "segments": [
                    {"text": s.text, "start": s.start, "duration": s.duration}
                    for s in self.segments
                ],
            },
            ensure_ascii=False,
            indent=2,
        )


@dataclass
class TranscriptConfig:
    """Configuration for transcript fetching."""

    languages: list[str] = field(default_factory=lambda: ["en"])
    timeout: int = 120
    strategies: list[str] | None = None  # None = use all available
    prefer_manual: bool = True
    debug: bool = False


@dataclass(frozen=True)
class VideoInfo:
    """Search result entry."""

    video_id: str
    title: str
    duration: int | None = None
    channel: str | None = None
