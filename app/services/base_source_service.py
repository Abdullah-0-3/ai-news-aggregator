from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from app.schemas import ArticleContent


class BaseSourceService(ABC):
    def __init__(self, source_name: str) -> None:
        self.source_name = source_name

    @abstractmethod
    def get_latest_articles(self, hours: int = 24) -> List[ArticleContent]:
        raise NotImplementedError

    def get_latest_articles_payload(self, hours: int = 24) -> List[dict]:
        items = self.get_latest_articles(hours=hours)
        return [item.model_dump(mode="json") for item in items]
