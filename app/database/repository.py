from __future__ import annotations

from datetime import datetime
from typing import Dict, List

from app.database.connection import get_session
from app.database.models import AnthropicArticle, OpenAIArticle


def _parse_iso_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        # Handles "...Z" and "+00:00" variants.
        cleaned = value.replace("Z", "+00:00")
        return datetime.fromisoformat(cleaned)
    except ValueError:
        return None


def _normalize_url(value: str | None) -> str:
    if not value:
        return ""
    return value.strip().rstrip("/")


class Repository:
    def __init__(self, session=None):
        self.session = session or get_session()

    def bulk_create_anthropic_articles(self, items: List[Dict[str, str]]) -> int:
        created = 0
        seen_urls = set()

        for item in items:
            url = _normalize_url(item.get("url"))
            if not url or url in seen_urls:
                continue

            seen_urls.add(url)
            existing = self.session.query(AnthropicArticle).filter_by(url=url).first()
            if existing:
                existing.title = item.get("title", "")
                existing.article = item.get("article", "")
                parsed = _parse_iso_datetime(item.get("published_at"))
                if parsed is not None:
                    existing.published_at = parsed
                continue

            article = AnthropicArticle(
                title=item.get("title", ""),
                article=item.get("article", ""),
                url=url,
                published_at=_parse_iso_datetime(item.get("published_at")),
            )
            self.session.add(article)
            created += 1

        self.session.commit()
        return created

    def bulk_create_openai_articles(self, items: List[Dict[str, str]]) -> int:
        created = 0
        seen_urls = set()

        for item in items:
            url = _normalize_url(item.get("url"))
            if not url or url in seen_urls:
                continue

            seen_urls.add(url)
            existing = self.session.query(OpenAIArticle).filter_by(url=url).first()
            if existing:
                existing.title = item.get("title", "")
                existing.article = item.get("article", "")
                parsed = _parse_iso_datetime(item.get("published_at"))
                if parsed is not None:
                    existing.published_at = parsed
                continue

            article = OpenAIArticle(
                title=item.get("title", ""),
                article=item.get("article", ""),
                url=url,
                published_at=_parse_iso_datetime(item.get("published_at")),
            )
            self.session.add(article)
            created += 1

        self.session.commit()
        return created

    def upsert_anthropic_articles(self, items: List[Dict[str, str]]) -> int:
        return self.bulk_create_anthropic_articles(items)

    def upsert_openai_articles(self, items: List[Dict[str, str]]) -> int:
        return self.bulk_create_openai_articles(items)

    def close(self) -> None:
        self.session.close()
