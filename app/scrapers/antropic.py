from __future__ import annotations

from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
import time
from typing import Dict, List
from urllib.request import Request, urlopen
from xml.etree import ElementTree

FEED_URLS = [
    "https://raw.githubusercontent.com/Olshansk/rss-feeds/main/feeds/feed_anthropic_research.xml",
    "https://raw.githubusercontent.com/Olshansk/rss-feeds/main/feeds/feed_anthropic_engineering.xml",
    "https://raw.githubusercontent.com/Olshansk/rss-feeds/main/feeds/feed_anthropic_news.xml",
]


def fetch_feed_xml(url: str, retries: int = 3, timeout: int = 20) -> bytes:
    request = Request(
        url,
        headers={
            "User-Agent": "ai-news-aggregator/0.1",
            "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.8",
        },
    )

    last_error: Exception | None = None
    for attempt in range(retries):
        try:
            with urlopen(request, timeout=timeout) as response:
                return response.read()
        except Exception as exc:
            last_error = exc
            if attempt < retries - 1:
                time.sleep(1)

    if last_error is not None:
        raise last_error
    raise RuntimeError("Failed to fetch RSS feed")


def parse_feed(xml_bytes: bytes) -> List[Dict[str, str]]:
    root = ElementTree.fromstring(xml_bytes)
    items: List[Dict[str, str]] = []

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
            {
                "title": title,
                "url": url,
                "published_at": dt.isoformat(),
            }
        )

    items.sort(key=lambda x: x["published_at"], reverse=True)
    return items


def filter_last_hours(items: List[Dict[str, str]], hours: int = 24) -> List[Dict[str, str]]:
    cutoff = datetime.now(UTC) - timedelta(hours=hours)
    result: List[Dict[str, str]] = []

    for item in items:
        published_at = datetime.fromisoformat(item["published_at"])
        if published_at >= cutoff:
            result.append(item)

    return result


def get_latest_anthropic_news(hours: int = 24) -> List[Dict[str, str]]:
    combined: List[Dict[str, str]] = []

    for feed_url in FEED_URLS:
        try:
            xml_bytes = fetch_feed_xml(feed_url)
            combined.extend(parse_feed(xml_bytes))
        except Exception:
            # Skip a broken/unreachable feed and continue with others.
            continue

    # Deduplicate by URL across feeds.
    seen_links = set()
    unique_items: List[Dict[str, str]] = []
    for item in combined:
        if item["url"] in seen_links:
            continue
        seen_links.add(item["url"])
        unique_items.append(item)

    unique_items.sort(key=lambda x: x["published_at"], reverse=True)
    return filter_last_hours(unique_items, hours=hours)


if __name__ == "__main__":
    news = get_latest_anthropic_news(hours=80)
    if not news:
        print("No Anthropic news in the last 80 hours.")
    else:
        print(f"Found {len(news)} item(s) in last 80 hours.\n")
        for item in news:
            print(f"- {item['title']}")
            print(f"  {item['url']}")
            print(f"  {item['published_at']}")
