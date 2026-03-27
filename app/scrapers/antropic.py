from __future__ import annotations

from typing import Dict, List
from app.scrapers.base import BaseRssScraper

FEED_URLS = [
    "https://raw.githubusercontent.com/Olshansk/rss-feeds/main/feeds/feed_anthropic_research.xml",
    "https://raw.githubusercontent.com/Olshansk/rss-feeds/main/feeds/feed_anthropic_engineering.xml",
    "https://raw.githubusercontent.com/Olshansk/rss-feeds/main/feeds/feed_anthropic_news.xml",
]


class AnthropicScraper(BaseRssScraper):
    def __init__(self) -> None:
        super().__init__(source_name="anthropic", feed_urls=FEED_URLS)


def get_latest_anthropic_news(hours: int = 24) -> List[Dict[str, str]]:
    scraper = AnthropicScraper()
    items = scraper.get_latest_articles(hours=hours)
    return [
        {
            "title": item.title,
            "url": item.url,
            "published_at": item.published_at.isoformat(),
        }
        for item in items
    ]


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
