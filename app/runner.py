from __future__ import annotations

import argparse
from typing import Any, Dict, List

from app.agent.email_agent import EmailAgent
from app.agent.ranking_agent import RankingAgent
from app.config import (
    DEFAULT_GEMINI_MODEL,
    DEFAULT_LOOKBACK_HOURS,
    DIGEST_TOP_K,
    EMAIL_FROM,
    EMAIL_HTML_TEMPLATE_PATH,
    EMAIL_TEXT_TEMPLATE_PATH,
    EMAIL_TO,
    ENABLE_EMAIL_DELIVERY,
    GEMINI_API_KEY,
    RANKING_MAX_ARTICLE_CHARS,
    RANKING_PROMPT_TEMPLATE_PATH,
    SMTP_HOST,
    SMTP_PASSWORD,
    SMTP_PORT,
    SMTP_USERNAME,
    SMTP_USE_SSL,
    USER_PREFERENCES_PROMPT_PATH,
    YOUTUBE_CHANNEL_MAP,
)
from app.database.connection import init_database
from app.database.repository import Repository
from app.schemas import PipelineResult, RankedDigestItem
from app.services.antropic_service import get_latest_anthropic_articles
from app.services.openai_service import get_latest_openai_articles
from app.services.youtube_service import get_latest_youtube_videos
from app.services.email_service import EmailService


class PipelineRunner:
    def __init__(self) -> None:
        self.ranking_agent = RankingAgent(
            preference_prompt_path=USER_PREFERENCES_PROMPT_PATH,
            ranking_prompt_template_path=RANKING_PROMPT_TEMPLATE_PATH,
            gemini_api_key=GEMINI_API_KEY,
            top_k=DIGEST_TOP_K,
            model_name=DEFAULT_GEMINI_MODEL,
            max_article_chars=RANKING_MAX_ARTICLE_CHARS,
        )

    @staticmethod
    def _to_youtube_payload(items: list) -> list[dict]:
        payload: list[dict] = []
        for item in items:
            row = item.model_dump(mode="json")
            url = str(row.get("url", ""))
            row["video_id"] = url.split("v=")[-1] if "v=" in url else ""
            payload.append(row)
        return payload

    def _send_email(self, repository: Repository, top_ranked: List[Dict[str, Any]]) -> tuple[bool, str, str]:
        if not ENABLE_EMAIL_DELIVERY:
            return False, "", "skipped: ENABLE_EMAIL_DELIVERY=false"

        email_candidates = repository.get_top_digests_by_score(limit=DIGEST_TOP_K)
        if not email_candidates:
            email_candidates = top_ranked
        if not email_candidates:
            email_candidates = repository.get_recent_digests(limit=DIGEST_TOP_K)

        if not email_candidates:
            return False, "", "skipped: no digests to send"

        email_agent = EmailAgent(
            html_template_path=EMAIL_HTML_TEMPLATE_PATH,
            text_template_path=EMAIL_TEXT_TEMPLATE_PATH,
        )
        email_payload = email_agent.build_email(email_candidates)

        email_service = EmailService(
            smtp_host=SMTP_HOST,
            smtp_port=SMTP_PORT,
            smtp_username=SMTP_USERNAME,
            smtp_password=SMTP_PASSWORD,
            email_from=EMAIL_FROM,
            email_to=EMAIL_TO,
            use_ssl=SMTP_USE_SSL,
        )

        try:
            email_service.send(
                subject=email_payload["subject"],
                html_body=email_payload["html"],
                text_body=email_payload["text"],
            )
            return True, str(email_payload["subject"]), "sent"
        except Exception as exc:
            return False, "", f"failed: {exc}"

    def run(self, hours: int = DEFAULT_LOOKBACK_HOURS) -> PipelineResult:
        init_database()

        anthropic_articles = get_latest_anthropic_articles(hours=hours)
        openai_articles = get_latest_openai_articles(hours=hours)
        youtube_videos = get_latest_youtube_videos(YOUTUBE_CHANNEL_MAP, hours=hours)
        youtube_articles = [item.model_dump(mode="json") for item in youtube_videos]

        repository = Repository()
        top_ranked: List[Dict[str, Any]] = []
        created_digests = 0
        email_sent = False
        email_subject = ""
        email_status = "not_attempted"

        try:
            repository.bulk_create_anthropic_articles(anthropic_articles)
            repository.bulk_create_openai_articles(openai_articles)
            repository.bulk_create_youtube_videos(self._to_youtube_payload(youtube_videos))

            unprocessed_articles = repository.get_unprocessed_articles(hours=hours)
            unprocessed_youtube = repository.get_unprocessed_youtube_videos(hours=hours)
            all_unprocessed = unprocessed_articles + unprocessed_youtube
            top_ranked = self.ranking_agent.rank_top(all_unprocessed, hours=hours)
            created_digests = repository.bulk_create_digests(top_ranked)
            email_sent, email_subject, email_status = self._send_email(repository, top_ranked)
        finally:
            repository.close()

        digest_models = [RankedDigestItem(**item) for item in top_ranked]
        return PipelineResult(
            anthropic=anthropic_articles,
            openai=openai_articles,
            youtube=youtube_articles,
            digests=digest_models,
            created_digests=created_digests,
            email_sent=email_sent,
            email_subject=email_subject,
            email_status=email_status,
            status="ok",
        )


def run(hours: int = DEFAULT_LOOKBACK_HOURS) -> Dict[str, Any]:
    pipeline = PipelineRunner()
    result = pipeline.run(hours=hours)
    payload = result.model_dump(mode="json")
    payload["digests"] = [item.model_dump(mode="json") for item in result.digests]
    return payload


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
    youtube_count = len(payload.get("youtube", []))
    total = anthropic_count + openai_count + youtube_count
    digest_count = len(payload.get("digests", []))
    created_digests = int(payload.get("created_digests", 0))
    email_sent = bool(payload.get("email_sent", False))
    email_subject = str(payload.get("email_subject", ""))
    email_status = str(payload.get("email_status", "not_attempted"))

    print(f"Lookback hours: {args.hours}")
    print(f"Anthropic articles: {anthropic_count}")
    print(f"OpenAI articles: {openai_count}")
    print(f"YouTube videos: {youtube_count}")
    print(f"Total items: {total}")
    print(f"Ranked digests (top {DIGEST_TOP_K}): {digest_count}")
    print(f"New digests inserted: {created_digests}")
    print(f"Email sent: {email_sent}")
    print(f"Email status: {email_status}")
    if email_subject:
        print(f"Email subject: {email_subject}")
    
    # Show digest details with sources
    if payload.get("digests"):
        print()
        print("Digest Details:")
        for i, digest in enumerate(payload["digests"][:DIGEST_TOP_K], 1):
            source = digest.get("source", "unknown").upper()
            score = digest.get("relevance_score", 0)
            print(f"  [{i}] {source:10s} | Score: {score:5.2f} | {digest.get('title', '')[:50]}...")


if __name__ == "__main__":
    main()
