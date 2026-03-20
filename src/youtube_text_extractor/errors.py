"""Exception hierarchy for youtube_text_extractor."""


class YouTubeTextExtractorError(Exception):
    """Base exception for all youtube_text_extractor errors."""


# -- Configuration -----------------------------------------------------------


class ConfigError(YouTubeTextExtractorError):
    """Invalid or missing configuration."""


class InvalidVideoIdError(ConfigError):
    """Could not extract a valid video ID from the given input."""


# -- Transcript --------------------------------------------------------------


class TranscriptError(YouTubeTextExtractorError):
    """Base class for transcript-related errors."""


class TranscriptNotFoundError(TranscriptError):
    """No transcript/captions available for this video."""


class TranscriptDisabledError(TranscriptError):
    """Transcripts are disabled for this video."""


class AllStrategiesExhaustedError(TranscriptError):
    """Every transcript strategy was tried and failed."""

    def __init__(self, video_id: str, errors: list[tuple[str, Exception]]) -> None:
        self.video_id = video_id
        self.errors = errors
        details = "; ".join(f"{name}: {exc}" for name, exc in errors)
        super().__init__(f"All strategies failed for {video_id}: {details}")


# -- Network -----------------------------------------------------------------


class NetworkError(YouTubeTextExtractorError):
    """Network-level failure."""


class IpBlockedError(NetworkError):
    """YouTube blocked the request (IP ban, rate-limiting)."""


# -- Search ------------------------------------------------------------------


class SearchError(YouTubeTextExtractorError):
    """Failed to search YouTube."""


# -- Whisper -----------------------------------------------------------------


class WhisperError(YouTubeTextExtractorError):
    """Whisper transcription failed."""
