#!/usr/bin/env python3
"""Fetch YouTube video transcript — OpenClaw wrapper.

Usage:
    python3 fetch_transcript.py <VIDEO_ID_OR_URL> [--lang LANG ...] [--json] [--timestamps]
"""

import argparse
import asyncio
import sys

from youtube_text_extractor import TranscriptConfig, get_transcript


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch YouTube transcript")
    parser.add_argument("source", help="YouTube video URL or video ID")
    parser.add_argument("--lang", nargs="+", default=["en"], help="Preferred languages")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output as JSON")
    parser.add_argument("--timestamps", action="store_true", help="Include timestamps")
    args = parser.parse_args()

    config = TranscriptConfig(languages=args.lang)

    try:
        result = asyncio.run(get_transcript(args.source, config=config))
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    if args.as_json:
        print(result.to_json())
    elif args.timestamps:
        print(result.to_text(timestamps=True))
    else:
        print(result.text)


if __name__ == "__main__":
    main()
