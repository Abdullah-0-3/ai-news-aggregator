from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Dict, List

# Anchor execution to repo root so imports are resolved from root -> app/*.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Keep current working directory at project root for relative paths.
os.chdir(PROJECT_ROOT)


def get_latest_anthropic_articles(hours: int = 24) -> List[Dict[str, str]]:
    """Return latest Anthropic items as title, article, and url."""
    from app.config import ARTICLE_CHAR_LIMIT
    from app.scrapers.antropic import get_latest_anthropic_news
    from app.services.content_extractor import url_to_markdown

    news_items = get_latest_anthropic_news(hours=hours)
    result: List[Dict[str, str]] = []

    for item in news_items:
        article = ""
        try:
            article = url_to_markdown(item["url"], char_limit=ARTICLE_CHAR_LIMIT)
        except Exception:
            # Keep processing remaining items even if one URL fails.
            article = ""

        result.append(
            {
                "title": item["title"],
                "article": article,
                "url": item["url"],
                "published_at": item.get("published_at"),
            }
        )

    return result


if __name__ == "__main__":
    articles = get_latest_anthropic_articles(hours=24)
    print(f"Total: {len(articles)}")
    for item in articles:
        print(f"- {item['title']}")
        print(f"  {item['url']}")
        print(f"  article chars: {len(item['article'])}")
