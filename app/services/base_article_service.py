from __future__ import annotations

from typing import List

from app.schemas import ArticleContent, ArticleMetadata
from app.services.base_source_service import BaseSourceService
from app.services.content_extractor import url_to_markdown


class BaseArticleService(BaseSourceService):
    def __init__(self, source_name: str, char_limit: int = 3000) -> None:
        super().__init__(source_name=source_name)
        self.source_name = source_name
        self.char_limit = char_limit

    def get_latest_metadata(self, hours: int) -> List[ArticleMetadata]:
        raise NotImplementedError

    def get_latest_articles(self, hours: int = 24) -> List[ArticleContent]:
        news_items = self.get_latest_metadata(hours=hours)
        results: List[ArticleContent] = []

        for item in news_items:
            article_text = ""
            try:
                article_text = url_to_markdown(item.url, char_limit=self.char_limit)
            except Exception:
                article_text = ""

            row = ArticleContent(
                source=self.source_name,
                title=item.title,
                url=item.url,
                article=article_text,
                published_at=item.published_at,
            )
            results.append(row)

        return results
