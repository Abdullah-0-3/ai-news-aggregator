from __future__ import annotations

from typing import Dict, List

from app.schemas import ArticleContent
from app.services.content_extractor import url_to_markdown


class BaseArticleService:
    def __init__(self, source_name: str, char_limit: int = 3000) -> None:
        self.source_name = source_name
        self.char_limit = char_limit

    def get_latest_metadata(self, hours: int) -> List[Dict[str, str]]:
        raise NotImplementedError

    def get_latest_articles(self, hours: int = 24) -> List[Dict[str, str]]:
        news_items = self.get_latest_metadata(hours=hours)
        results: List[Dict[str, str]] = []

        for item in news_items:
            article_text = ""
            try:
                article_text = url_to_markdown(item["url"], char_limit=self.char_limit)
            except Exception:
                article_text = ""

            row = ArticleContent(
                source=self.source_name,
                title=item.get("title", ""),
                url=item.get("url", ""),
                article=article_text,
                published_at=item.get("published_at"),
            )
            results.append(row.model_dump())

        return results
