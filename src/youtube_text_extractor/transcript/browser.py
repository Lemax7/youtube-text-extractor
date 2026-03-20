"""Tier 3: Playwright + tubetranscript.com browser scraping."""

from __future__ import annotations

import asyncio
import logging
from typing import TYPE_CHECKING

from youtube_text_extractor.errors import TranscriptNotFoundError
from youtube_text_extractor.transcript.base import ITranscriptStrategy

if TYPE_CHECKING:
    from youtube_text_extractor.config import TranscriptConfig, TranscriptResult

logger = logging.getLogger(__name__)

_USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

_EXTRACT_JS = """() => {
    const links = document.querySelectorAll('a[href*="&t="]');
    if (links.length > 0) {
        const results = [];
        for (const link of links) {
            const container = link.parentElement;
            if (!container) continue;
            const href = link.getAttribute('href') || '';
            const tMatch = href.match(/[&?]t=(\\d+)/);
            const startSec = tMatch ? parseInt(tMatch[1]) : 0;
            for (const child of container.children) {
                if (child.tagName === 'A') continue;
                const t = child.textContent.trim();
                if (t && t.length > 5) {
                    results.push({text: t, start: startSec});
                    break;
                }
            }
        }
        return results.length > 0 ? results : null;
    }
    const panel = document.querySelector('[role="tabpanel"]');
    if (panel) {
        const walker = document.createTreeWalker(panel, NodeFilter.SHOW_TEXT);
        const texts = [], seen = new Set();
        while (walker.nextNode()) {
            const t = walker.currentNode.textContent.trim();
            if (t && t.length > 10 &&
                !t.includes('Копировать') && !t.includes('Скачать') &&
                !t.includes('Загрузка') && !t.match(/^\\d+%$/) &&
                !t.match(/^\\d{2}:\\d{2}$/) && !seen.has(t)) {
                seen.add(t);
                texts.push({text: t, start: 0});
            }
        }
        return texts.length > 0 ? texts : null;
    }
    return null;
}"""


class BrowserStrategy(ITranscriptStrategy):
    """Fetch transcript via Playwright + tubetranscript.com."""

    def __init__(self) -> None:
        # Verify playwright is available at import time
        import playwright  # noqa: F401

    async def fetch(self, video_id: str, config: TranscriptConfig) -> TranscriptResult:

        return await asyncio.to_thread(self._fetch_sync, video_id, config)

    def _fetch_sync(self, video_id: str, config: TranscriptConfig) -> TranscriptResult:
        import time

        from playwright.sync_api import sync_playwright

        from youtube_text_extractor.config import TranscriptResult, TranscriptSegment

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                ctx = browser.new_context(user_agent=_USER_AGENT)
                page = ctx.new_page()

                # Accept cookies
                page.goto("https://tubetranscript.com/ru/", wait_until="domcontentloaded")
                time.sleep(2)
                try:
                    btn = page.get_by_role("button", name="Continue with Recommended")
                    if btn.is_visible(timeout=5000):
                        btn.click()
                        time.sleep(1)
                except Exception:
                    pass

                # Navigate to transcript page
                page.goto(
                    f"https://tubetranscript.com/ru/watch?v={video_id}",
                    wait_until="domcontentloaded",
                )

                # Wait for transcript to load
                try:
                    page.wait_for_function(
                        "() => document.querySelectorAll('a[href*=\"&t=\"]').length >= 3",
                        timeout=config.timeout * 1000,
                    )
                except Exception:
                    try:
                        page.wait_for_selector('button:has-text("Копировать")', timeout=10000)
                        time.sleep(2)
                    except Exception:
                        pass

                time.sleep(2)

                raw = page.evaluate(_EXTRACT_JS)

            finally:
                browser.close()

        if not raw:
            raise TranscriptNotFoundError(f"Browser strategy found no transcript for {video_id}")

        segments = [
            TranscriptSegment(
                text=item["text"],
                start=float(item.get("start", 0)),
                duration=0.0,
            )
            for item in raw
        ]

        return TranscriptResult(
            video_id=video_id,
            language="auto",
            segments=segments,
            strategy_used=self.name,
            is_auto_generated=True,
        )

    @property
    def name(self) -> str:
        return "browser"
