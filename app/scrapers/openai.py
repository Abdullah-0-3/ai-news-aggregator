from __future__ import annotations

from typing import Dict, List
from app.scrapers.base import BaseRssScraper

FEED_URLS = [
    "https://openai.com/news/rss.xml",
    "https://raw.githubusercontent.com/Olshansk/rss-feeds/refs/heads/main/feeds/feed_openai_research.xml",
]


class OpenAIScraper(BaseRssScraper):
    def __init__(self) -> None:
        super().__init__(source_name="openai", feed_urls=FEED_URLS)


def get_latest_openai_news(hours: int = 24) -> List[Dict[str, str]]:
    scraper = OpenAIScraper()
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
    news = get_latest_openai_news(hours=80)
    if not news:
        print("No OpenAI news in the last 24 hours.")
    else:
        print(f"Found {len(news)} item(s) in last 24 hours.\n")
        for item in news:
            print(f"- {item['title']}")
            print(f"  {item['url']}")
            print(f"  {item['published_at']}")
