#!/usr/bin/env python3
"""Search YouTube for videos — OpenClaw wrapper.

Usage:
    python3 search_videos.py "query" [--limit N]
"""

import argparse
import sys

from youtube_text_extractor import search_videos


def main() -> None:
    parser = argparse.ArgumentParser(description="Search YouTube videos")
    parser.add_argument("query", help="Search query")
    parser.add_argument("--limit", type=int, default=5, help="Number of results (default 5)")
    args = parser.parse_args()

    try:
        videos = search_videos(args.query, limit=args.limit)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    if not videos:
        print("No videos found.", file=sys.stderr)
        sys.exit(1)

    for v in videos:
        dur = ""
        if v.duration:
            m, s = divmod(v.duration, 60)
            dur = f" ({m}:{s:02d})"
        print(f"{v.video_id} | {v.title}{dur}")


if __name__ == "__main__":
    main()
