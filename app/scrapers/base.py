from __future__ import annotations

from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
import time
from typing import List
from urllib.request import Request, urlopen
from xml.etree import ElementTree

from app.schemas import ArticleMetadata


class BaseRssScraper:
    def __init__(
        self,
        source_name: str,
        feed_urls: List[str],
        retries: int = 3,
        timeout: int = 20,
    ) -> None:
        self.source_name = source_name
        self.feed_urls = feed_urls
        self.retries = retries
        self.timeout = timeout

    def _fetch_feed_xml(self, url: str) -> bytes:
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
        raise RuntimeError(f"Failed to fetch RSS feed for {self.source_name}")

    def _parse_feed(self, xml_bytes: bytes) -> List[ArticleMetadata]:
        root = ElementTree.fromstring(xml_bytes)
        items: List[ArticleMetadata] = []

        for node in root.findall("./channel/item"):
            title = (node.findtext("title") or "").strip()
            url = (node.findtext("link") or "").strip()
            pub_date = (node.findtext("pubDate") or "").strip()

            if not title or not url or not pub_date:
                continue

            dt = parsedate_to_datetime(pub_date)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=UTC)
            else:
                dt = dt.astimezone(UTC)

            items.append(
                ArticleMetadata(
                    title=title,
                    url=self._normalize_url(url),
                    published_at=dt,
                )
            )

        items.sort(key=lambda x: x.published_at, reverse=True)
        return items

    def _filter_last_hours(self, items: List[ArticleMetadata], hours: int) -> List[ArticleMetadata]:
        cutoff = datetime.now(UTC) - timedelta(hours=hours)
        return [item for item in items if item.published_at >= cutoff]

    @staticmethod
    def _normalize_url(value: str) -> str:
        return value.strip().rstrip("/")

    def get_latest_articles(self, hours: int = 24) -> List[ArticleMetadata]:
        combined: List[ArticleMetadata] = []

        for feed_url in self.feed_urls:
            try:
                xml_bytes = self._fetch_feed_xml(feed_url)
                combined.extend(self._parse_feed(xml_bytes))
            except Exception:
                # Continue if a feed is temporarily down.
                continue

        seen_urls = set()
        unique_items: List[ArticleMetadata] = []
        for item in combined:
            if item.url in seen_urls:
                continue
            seen_urls.add(item.url)
            unique_items.append(item)

        unique_items.sort(key=lambda x: x.published_at, reverse=True)
        return self._filter_last_hours(unique_items, hours=hours)
