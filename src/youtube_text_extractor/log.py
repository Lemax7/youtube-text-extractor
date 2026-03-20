"""Logging configuration for youtube_text_extractor."""

from __future__ import annotations

import logging
import sys


def setup_logging(debug: bool = False) -> logging.Logger:
    """Configure and return the package-level logger."""
    logger = logging.getLogger("youtube_text_extractor")

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
        logger.addHandler(handler)

    logger.setLevel(logging.DEBUG if debug else logging.INFO)
    return logger
