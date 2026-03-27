from __future__ import annotations

from typing import Dict, List
from app.config import ARTICLE_CHAR_LIMIT
from app.scrapers.openai import get_latest_openai_news
from app.services.base_article_service import BaseArticleService


class OpenAIArticleService(BaseArticleService):
    def __init__(self, char_limit: int = ARTICLE_CHAR_LIMIT) -> None:
        super().__init__(source_name="openai", char_limit=char_limit)

    def get_latest_metadata(self, hours: int) -> List[Dict[str, str]]:
        return get_latest_openai_news(hours=hours)


def get_latest_openai_articles(hours: int = 24) -> List[Dict[str, str]]:
    service = OpenAIArticleService()
    return service.get_latest_articles(hours=hours)


if __name__ == "__main__":
    articles = get_latest_openai_articles(hours=24)
    print(f"Total: {len(articles)}")
    for item in articles:
        print(f"- {item['title']}")
        print(f"  {item['url']}")
        print(f"  article chars: {len(item['article'])}")
