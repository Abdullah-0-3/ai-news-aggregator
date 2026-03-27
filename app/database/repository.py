from __future__ import annotations

from datetime import datetime, timedelta
from typing import Dict, List

from app.database.connection import get_session
from app.database.models import AnthropicArticle, Digest, OpenAIArticle, YouTubeVideo


def _parse_iso_datetime(value: str | datetime | None) -> datetime | None:
    if not value:
        return None
    if isinstance(value, datetime):
        return value
    try:
        # Handles "...Z" and "+00:00" variants.
        cleaned = str(value).replace("Z", "+00:00")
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

    def get_unprocessed_articles(self, hours: int = 24) -> List[Dict[str, str]]:
        cutoff = datetime.utcnow() - timedelta(hours=hours)

        processed_keys = {
            (row.source, _normalize_url(row.url))
            for row in self.session.query(Digest.source, Digest.url).all()
        }

        articles: List[Dict[str, str]] = []

        anthropic_rows = self.session.query(AnthropicArticle).all()
        for row in anthropic_rows:
            url = _normalize_url(row.url)
            if not url or ("anthropic", url) in processed_keys:
                continue

            published_at = row.published_at or row.created_at
            if published_at and published_at < cutoff:
                continue

            articles.append(
                {
                    "source": "anthropic",
                    "title": row.title,
                    "url": url,
                    "article": row.article,
                    "published_at": row.published_at.isoformat() if row.published_at else None,
                }
            )

        openai_rows = self.session.query(OpenAIArticle).all()
        for row in openai_rows:
            url = _normalize_url(row.url)
            if not url or ("openai", url) in processed_keys:
                continue

            published_at = row.published_at or row.created_at
            if published_at and published_at < cutoff:
                continue

            articles.append(
                {
                    "source": "openai",
                    "title": row.title,
                    "url": url,
                    "article": row.article,
                    "published_at": row.published_at.isoformat() if row.published_at else None,
                }
            )

        return articles

    def bulk_create_digests(self, items: List[Dict[str, str]]) -> int:
        created = 0
        seen_keys = set()

        for item in items:
            source = (item.get("source") or "").strip().lower()
            url = _normalize_url(item.get("url"))
            if not source or not url:
                continue

            key = (source, url)
            if key in seen_keys:
                continue
            seen_keys.add(key)

            existing = self.session.query(Digest).filter_by(source=source, url=url).first()
            if existing:
                continue

            digest = Digest(
                source=source,
                title=item.get("title", ""),
                url=url,
                summary=item.get("summary", ""),
                relevance_score=float(item.get("relevance_score", 0.0)),
                published_at=_parse_iso_datetime(item.get("published_at")),
            )
            self.session.add(digest)
            created += 1

        self.session.commit()
        return created

    def get_recent_digests(self, limit: int = 10) -> List[Dict[str, str]]:
        rows = self.session.query(Digest).order_by(Digest.created_at.desc()).limit(limit).all()
        return [
            {
                "source": row.source,
                "title": row.title,
                "url": row.url,
                "summary": row.summary,
                "relevance_score": row.relevance_score,
                "published_at": row.published_at.isoformat() if row.published_at else None,
                "created_at": row.created_at.isoformat() if row.created_at else None,
            }
            for row in rows
        ]

    def get_top_digests_by_score(self, limit: int = 10) -> List[Dict[str, str]]:
        rows = (
            self.session.query(Digest)
            .order_by(Digest.relevance_score.desc(), Digest.created_at.desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "source": row.source,
                "title": row.title,
                "url": row.url,
                "summary": row.summary,
                "relevance_score": row.relevance_score,
                "published_at": row.published_at.isoformat() if row.published_at else None,
                "created_at": row.created_at.isoformat() if row.created_at else None,
            }
            for row in rows
        ]

    def bulk_create_youtube_videos(self, items: List[Dict[str, str]]) -> int:
        """Create YouTube videos with deduplication by video_id."""
        created = 0
        seen_video_ids = set()

        for item in items:
            video_id = (item.get("video_id") or "").strip()
            if not video_id or video_id in seen_video_ids:
                continue

            seen_video_ids.add(video_id)
            existing = self.session.query(YouTubeVideo).filter_by(video_id=video_id).first()
            if existing:
                # Update transcript if provided
                if item.get("transcript"):
                    existing.transcript = item.get("transcript", "")
                continue

            video = YouTubeVideo(
                video_id=video_id,
                title=item.get("title", ""),
                url=item.get("url", ""),
                channel_id=item.get("channel_id", ""),
                channel_name=item.get("channel_name", ""),
                transcript=item.get("transcript", ""),
                published_at=_parse_iso_datetime(item.get("published_at")),
            )
            self.session.add(video)
            created += 1

        self.session.commit()
        return created

    def get_unprocessed_youtube_videos(self, hours: int = 24) -> List[Dict[str, str]]:
        """Get YouTube videos not yet in Digest table."""
        cutoff = datetime.utcnow() - timedelta(hours=hours)

        processed_urls = {
            row.url for row in self.session.query(Digest.url).filter(Digest.source == "youtube").all()
        }

        videos: List[Dict[str, str]] = []
        rows = self.session.query(YouTubeVideo).all()

        for row in rows:
            if row.url in processed_urls:
                continue

            published_at = row.published_at or row.created_at
            if published_at and published_at < cutoff:
                continue

            videos.append(
                {
                    "source": "youtube",
                    "title": row.title,
                    "url": row.url,
                    "article": row.transcript or f"Video summary: {row.title}",
                    "published_at": row.published_at.isoformat() if row.published_at else None,
                }
            )

        return videos

    def close(self) -> None:
        self.session.close()
