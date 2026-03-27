from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ArticleMetadata(BaseModel):
    title: str
    url: str
    published_at: datetime


class ArticleContent(BaseModel):
    source: str
    title: str
    url: str
    article: str
    published_at: datetime | None = None


class RankedDigestItem(BaseModel):
    source: str
    title: str
    url: str
    summary: str
    relevance_score: float
    published_at: str | None = None
    reasoning: str = ""


class EmailPayload(BaseModel):
    subject: str
    html: str
    text: str


class PipelineResult(BaseModel):
    anthropic: list[dict] = Field(default_factory=list)
    openai: list[dict] = Field(default_factory=list)
    youtube: list[dict] = Field(default_factory=list)
    digests: list[RankedDigestItem] = Field(default_factory=list)
    created_digests: int = 0
    email_sent: bool = False
    email_subject: str = ""
    email_status: str = "not_attempted"
    status: Literal["ok", "error"] = "ok"
