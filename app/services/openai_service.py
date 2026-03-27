from __future__ import annotations

from app.config import ARTICLE_CHAR_LIMIT
from app.scrapers.openai import OpenAIScraper
from app.schemas import ArticleMetadata
from app.services.base_article_service import BaseArticleService


class OpenAIArticleService(BaseArticleService):
    def __init__(self, char_limit: int = ARTICLE_CHAR_LIMIT) -> None:
        super().__init__(source_name="openai", char_limit=char_limit)
        self.scraper = OpenAIScraper()

    def get_latest_metadata(self, hours: int) -> list[ArticleMetadata]:
        return self.scraper.get_latest_articles(hours=hours)


def get_latest_openai_articles(hours: int = 24) -> list[dict]:
    service = OpenAIArticleService()
    return service.get_latest_articles_payload(hours=hours)


if __name__ == "__main__":
    articles = get_latest_openai_articles(hours=24)
    print(f"Total: {len(articles)}")
    for item in articles:
        print(f"- {item['title']}")
        print(f"  {item['url']}")
        print(f"  article chars: {len(item['article'])}")
