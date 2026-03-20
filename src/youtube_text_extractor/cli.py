"""Command-line interface for youtube_text_extractor."""

from __future__ import annotations

import argparse
import asyncio
import sys


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="youtube-text-extractor",
        description="Extract text transcripts from YouTube videos.",
    )
    parser.add_argument(
        "source",
        nargs="?",
        help="YouTube video URL or video ID",
    )
    parser.add_argument(
        "--search",
        metavar="QUERY",
        help="Search YouTube instead of fetching a transcript",
    )
    parser.add_argument(
        "-l",
        "--languages",
        nargs="+",
        default=["en"],
        help="Preferred languages (default: en)",
    )
    parser.add_argument(
        "-f",
        "--format",
        choices=["text", "json"],
        default="text",
        help="Output format (default: text)",
    )
    parser.add_argument(
        "-o",
        "--output",
        metavar="FILE",
        help="Write output to file instead of stdout",
    )
    parser.add_argument(
        "-s",
        "--strategy",
        nargs="+",
        help="Only use specific strategies (youtube_api, ytdlp, browser, whisper)",
    )
    parser.add_argument(
        "--timestamps",
        action="store_true",
        help="Include timestamps in text output",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=5,
        help="Number of search results (default: 5)",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging",
    )
    return parser


def main() -> None:
    """CLI entry point."""
    parser = _build_parser()
    args = parser.parse_args()

    if args.search:
        _run_search(args)
    elif args.source:
        asyncio.run(_run_transcript(args))
    else:
        parser.print_help()
        sys.exit(1)


def _run_search(args: argparse.Namespace) -> None:
    from youtube_text_extractor import search_videos

    try:
        videos = search_videos(args.search, limit=args.limit)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    if not videos:
        print("No videos found.", file=sys.stderr)
        sys.exit(1)

    lines: list[str] = []
    for v in videos:
        dur = ""
        if v.duration:
            m, s = divmod(v.duration, 60)
            dur = f" ({m}:{s:02d})"
        lines.append(f"{v.video_id} | {v.title}{dur}")

    output = "\n".join(lines)
    _write_output(output, args.output)


async def _run_transcript(args: argparse.Namespace) -> None:
    from youtube_text_extractor import TranscriptConfig, get_transcript, setup_logging

    if args.debug:
        setup_logging(debug=True)

    config = TranscriptConfig(
        languages=args.languages,
        strategies=args.strategy,
        debug=args.debug,
    )

    try:
        result = await get_transcript(args.source, config=config)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    if args.format == "json":
        output = result.to_json()
    else:
        output = result.to_text(timestamps=args.timestamps)

    _write_output(output, args.output)


def _write_output(text: str, filepath: str | None) -> None:
    if filepath:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Written to {filepath}", file=sys.stderr)
    else:
        print(text)
