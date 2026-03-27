from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class ArticleMetadata(BaseModel):
    title: str
    url: str
    published_at: datetime


class ArticleContent(BaseModel):
    source: str
    title: str
    url: str
    article: str
    published_at: str | None = None
