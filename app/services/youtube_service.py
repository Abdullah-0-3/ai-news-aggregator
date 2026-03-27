from __future__ import annotations

from typing import List

from app.schemas import ArticleMetadata, ArticleContent
from app.scrapers.youtube import YouTubeScraper
from app.services.base_source_service import BaseSourceService


class YouTubeService(BaseSourceService):
    """Service to fetch YouTube videos and their transcripts."""

    def __init__(self, channel_map: dict[str, str]):
        """
        Args:
            channel_map: dict mapping channel names to channel IDs
        """
        super().__init__(source_name="youtube")
        self.channel_map = channel_map
        self.scraper = YouTubeScraper(channel_map)

    def _get_transcript(self, video_url: str) -> str:
        """Fetch transcript for a video using youtube-transcript-api."""
        try:
            from youtube_transcript_api import YouTubeTranscriptApi

            # Extract video ID from URL: https://www.youtube.com/watch?v=VIDEO_ID
            video_id = video_url.split("v=")[-1]
            if not video_id:
                return ""

            try:
                transcripts = YouTubeTranscriptApi.list_transcripts(video_id)
                transcript = transcripts.find_transcript(['en'])
                transcript_text = " ".join([item["text"] for item in transcript.fetch()])
                return transcript_text
            except Exception:
                # Fallback for shorts or if transcript not available
                return ""
        except Exception as exc:
            print(f"Error fetching transcript for {video_url}: {exc}")
            return ""

    def get_latest_metadata(self, hours: int = 24) -> List[ArticleMetadata]:
        """Get latest YouTube video metadata."""
        return self.scraper.get_latest_articles(hours=hours)

    def get_latest_articles(self, hours: int = 24) -> List[ArticleContent]:
        """Get latest YouTube videos with transcripts."""
        metadata_items = self.get_latest_metadata(hours=hours)
        videos: List[ArticleContent] = []

        for item in metadata_items:
            transcript = self._get_transcript(item.url)
            content = transcript or f"Video summary: {item.title}"

            videos.append(
                ArticleContent(
                    source="youtube",
                    title=item.title,
                    url=item.url,
                    article=content,
                    published_at=item.published_at,
                )
            )

        return videos

    def get_latest_videos(self, hours: int = 24) -> List[ArticleContent]:
        return self.get_latest_articles(hours=hours)


def get_latest_youtube_videos(channel_map: dict, hours: int = 24) -> List[ArticleContent]:
    """Backward-compatible function to get latest YouTube videos with transcripts."""
    service = YouTubeService(channel_map)
    return service.get_latest_articles(hours=hours)

