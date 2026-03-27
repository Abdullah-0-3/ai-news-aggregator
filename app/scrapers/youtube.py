from __future__ import annotations

from datetime import UTC, datetime, timedelta
from urllib.request import Request, urlopen
from xml.etree import ElementTree
import time
from typing import List

from app.schemas import ArticleMetadata


class YouTubeScraper:
    """Scrapes latest videos from YouTube channels using RSS feeds (no API key needed)."""

    def __init__(self, channel_map: dict[str, str], retries: int = 3, timeout: int = 20):
        """
        Args:
            channel_map: dict mapping channel names to channel IDs
                        e.g., {"danmartell": "UCxxxxxx", "vaibhav": "UCyyyyyy"}
            retries: Number of retry attempts for feed fetches
            timeout: Request timeout in seconds
        """
        self.channel_map = channel_map
        self.retries = retries
        self.timeout = timeout

    @staticmethod
    def _normalize_url(value: str) -> str:
        return value.strip().rstrip("/")

    def _fetch_rss_feed(self, channel_id: str) -> bytes:
        """Fetch RSS feed for a YouTube channel."""
        url = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
        request = Request(
            url,
            headers={
                "User-Agent": "ai-news-aggregator/0.1",
                "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.8",
            },
        )

        last_error: Exception | None = None
        for attempt in range(self.retries):
            try:
                with urlopen(request, timeout=self.timeout) as response:
                    return response.read()
            except Exception as exc:
                last_error = exc
                if attempt < self.retries - 1:
                    time.sleep(1)

        if last_error is not None:
            raise last_error
        raise RuntimeError(f"Failed to fetch RSS feed for channel {channel_id}")

    def _parse_rss_feed(self, xml_bytes: bytes, channel_name: str) -> List[ArticleMetadata]:
        """Parse YouTube RSS feed and extract video metadata."""
        try:
            root = ElementTree.fromstring(xml_bytes)
            items: List[ArticleMetadata] = []

            # YouTube RSS uses Atom format
            for entry in root.findall("{http://www.w3.org/2005/Atom}entry"):
                title_elem = entry.find("{http://www.w3.org/2005/Atom}title")
                link_elem = entry.find("{http://www.w3.org/2005/Atom}link")
                published_elem = entry.find("{http://www.w3.org/2005/Atom}published")

                title = (title_elem.text or "").strip() if title_elem is not None else ""
                url = link_elem.get("href", "").strip() if link_elem is not None else ""
                published_at = (published_elem.text or "").strip() if published_elem is not None else ""

                if not title or not url:
                    continue

                # Skip Shorts and keep only standard long-form video links.
                if "/shorts/" in url.lower():
                    continue

                # Parse ISO 8601 datetime
                try:
                    dt = datetime.fromisoformat(published_at.replace("Z", "+00:00"))
                except (ValueError, TypeError):
                    dt = datetime.now(UTC)

                items.append(
                    ArticleMetadata(
                        title=title,
                        url=self._normalize_url(url),
                        published_at=dt,
                    )
                )

            items.sort(key=lambda x: x.published_at, reverse=True)
            return items
        except Exception as exc:
            print(f"Error parsing RSS feed for {channel_name}: {exc}")
            return []

    def _filter_last_hours(self, items: List[ArticleMetadata], hours: int) -> List[ArticleMetadata]:
        """Filter videos published within the last N hours."""
        cutoff = datetime.now(UTC) - timedelta(hours=hours)
        return [item for item in items if item.published_at >= cutoff]

    def get_latest_articles(self, hours: int = 24) -> List[ArticleMetadata]:
        """Get latest videos from all configured channels."""
        combined: List[ArticleMetadata] = []

        for channel_name, channel_id in self.channel_map.items():
            try:
                xml_bytes = self._fetch_rss_feed(channel_id)
                videos = self._parse_rss_feed(xml_bytes, channel_name)
                combined.extend(videos)
            except Exception as exc:
                print(f"Error fetching videos from {channel_name}: {exc}")
                continue

        # Deduplicate by URL
        seen_urls = set()
        unique_items: List[ArticleMetadata] = []
        for item in combined:
            if item.url in seen_urls:
                continue
            seen_urls.add(item.url)
            unique_items.append(item)

        unique_items.sort(key=lambda x: x.published_at, reverse=True)
        return self._filter_last_hours(unique_items, hours=hours)


def get_latest_youtube_videos(channel_map: dict, hours: int = 24) -> List[ArticleMetadata]:
    """Backward-compatible function to get latest YouTube videos."""
    scraper = YouTubeScraper(channel_map)
    return scraper.get_latest_articles(hours=hours)
