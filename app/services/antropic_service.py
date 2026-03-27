from __future__ import annotations

from app.config import ARTICLE_CHAR_LIMIT
from app.scrapers.antropic import AnthropicScraper
from app.schemas import ArticleMetadata
from app.services.base_article_service import BaseArticleService


class AnthropicArticleService(BaseArticleService):
    def __init__(self, char_limit: int = ARTICLE_CHAR_LIMIT) -> None:
        super().__init__(source_name="anthropic", char_limit=char_limit)
        self.scraper = AnthropicScraper()

    def get_latest_metadata(self, hours: int) -> list[ArticleMetadata]:
        return self.scraper.get_latest_articles(hours=hours)


def get_latest_anthropic_articles(hours: int = 24) -> list[dict]:
    service = AnthropicArticleService()
    return service.get_latest_articles_payload(hours=hours)


if __name__ == "__main__":
    articles = get_latest_anthropic_articles(hours=24)
    print(f"Total: {len(articles)}")
    for item in articles:
        print(f"- {item['title']}")
        print(f"  {item['url']}")
        print(f"  article chars: {len(item['article'])}")
