from __future__ import annotations

import argparse
from typing import Dict, List

from app.config import DEFAULT_LOOKBACK_HOURS
from app.database.connection import init_database
from app.database.repository import Repository
from app.services.antropic_service import get_latest_anthropic_articles
from app.services.openai_service import get_latest_openai_articles


def run(hours: int = DEFAULT_LOOKBACK_HOURS) -> Dict[str, List[Dict[str, str]]]:
    init_database()

    anthropic_articles = get_latest_anthropic_articles(hours=hours)
    openai_articles = get_latest_openai_articles(hours=hours)

    repository = Repository()
    try:
        repository.bulk_create_anthropic_articles(anthropic_articles)
        repository.bulk_create_openai_articles(openai_articles)
    finally:
        repository.close()

    return {
        "anthropic": anthropic_articles,
        "openai": openai_articles,
    }


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run AI news aggregation pipeline")
    parser.add_argument(
        "--hours",
        type=int,
        default=DEFAULT_LOOKBACK_HOURS,
        help=f"Lookback window in hours (default: {DEFAULT_LOOKBACK_HOURS})",
    )
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    payload = run(hours=args.hours)

    anthropic_count = len(payload["anthropic"])
    openai_count = len(payload["openai"])
    total = anthropic_count + openai_count

    print(f"Lookback hours: {args.hours}")
    print(f"Anthropic articles: {anthropic_count}")
    print(f"OpenAI articles: {openai_count}")
    print(f"Total articles: {total}")


if __name__ == "__main__":
    main()
