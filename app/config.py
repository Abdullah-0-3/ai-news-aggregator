from __future__ import annotations

import json
import os
from typing import Dict

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()


class YouTubeSettings(BaseModel):
	channels: Dict[str, str] = Field(
		default_factory=lambda: {
			"danmartell": "UCA-mWX9CvCTVFWRMb9bKc9w",
			"vaibhavsisinty": "UClXAalunTPaX1YV185DWUeg",
		}
	)


class AppSettings(BaseSettings):
	model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

	default_lookback_hours: int = 80
	article_char_limit: int = 3000
	database_url: str = "sqlite:///db.sqlite"
	digest_top_k: int = 3

	user_preferences_prompt_path: str = "app/prompts/user_preferences.txt"
	ranking_prompt_template_path: str = "app/prompts/ranking_prompt_template.txt"

	default_gemini_model: str = "gemini-1.5-flash"
	gemini_api_key: str = ""
	ranking_max_article_chars: int = 3000

	enable_email_delivery: bool = True
	email_from: str = ""
	email_to: str = ""
	email_app_password: str = ""

	smtp_host: str = "smtp.gmail.com"
	smtp_port: int = 465
	smtp_use_ssl: bool = True
	smtp_username: str = ""
	smtp_password: str = ""

	email_html_template_path: str = "app/prompts/email_html_template.html"
	email_text_template_path: str = "app/prompts/email_text_template.txt"

	youtube_channels_json: str = ""

	def youtube_settings(self) -> YouTubeSettings:
		if not self.youtube_channels_json.strip():
			return YouTubeSettings()

		try:
			parsed = json.loads(self.youtube_channels_json)
			if isinstance(parsed, dict):
				cleaned = {str(k): str(v) for k, v in parsed.items() if str(k).strip() and str(v).strip()}
				if cleaned:
					return YouTubeSettings(channels=cleaned)
		except Exception:
			pass
		return YouTubeSettings()


settings = AppSettings(
	default_lookback_hours=int(os.getenv("DEFAULT_LOOKBACK_HOURS", 80)),
	article_char_limit=int(os.getenv("ARTICLE_CHAR_LIMIT", 3000)),
	database_url=os.getenv("DATABASE_URL", "sqlite:///db.sqlite"),
	digest_top_k=int(os.getenv("DIGEST_TOP_K", 3)),
	user_preferences_prompt_path=os.getenv("USER_PREFERENCES_PROMPT_PATH", "app/prompts/user_preferences.txt"),
	ranking_prompt_template_path=os.getenv("RANKING_PROMPT_TEMPLATE_PATH", "app/prompts/ranking_prompt_template.txt"),
	default_gemini_model=os.getenv("DEFAULT_GEMINI_MODEL", "gemini-1.5-flash"),
	gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
	ranking_max_article_chars=int(os.getenv("RANKING_MAX_ARTICLE_CHARS", 3000)),
	enable_email_delivery=os.getenv("ENABLE_EMAIL_DELIVERY", "true").strip().lower() in {"1", "true", "yes", "on"},
	email_from=os.getenv("EMAIL_FROM", ""),
	email_to=os.getenv("EMAIL_TO", ""),
	email_app_password=os.getenv("EMAIL_APP_PASSWORD", ""),
	smtp_host=os.getenv("SMTP_HOST", "smtp.gmail.com"),
	smtp_port=int(os.getenv("SMTP_PORT", 465)),
	smtp_use_ssl=os.getenv("SMTP_USE_SSL", "true").strip().lower() in {"1", "true", "yes", "on"},
	smtp_username=os.getenv("SMTP_USERNAME", os.getenv("EMAIL_FROM", "")),
	smtp_password=os.getenv("SMTP_PASSWORD", os.getenv("EMAIL_APP_PASSWORD", "")),
	email_html_template_path=os.getenv("EMAIL_HTML_TEMPLATE_PATH", "app/prompts/email_html_template.html"),
	email_text_template_path=os.getenv("EMAIL_TEXT_TEMPLATE_PATH", "app/prompts/email_text_template.txt"),
	youtube_channels_json=os.getenv("YOUTUBE_CHANNELS_JSON", ""),
)

# Backward-compatible exports.
DEFAULT_LOOKBACK_HOURS = settings.default_lookback_hours
ARTICLE_CHAR_LIMIT = settings.article_char_limit
DEFAULT_DATABASE_URL = settings.database_url
DIGEST_TOP_K = settings.digest_top_k

USER_PREFERENCES_PROMPT_PATH = settings.user_preferences_prompt_path
RANKING_PROMPT_TEMPLATE_PATH = settings.ranking_prompt_template_path
DEFAULT_GEMINI_MODEL = settings.default_gemini_model
GEMINI_API_KEY = settings.gemini_api_key
RANKING_MAX_ARTICLE_CHARS = settings.ranking_max_article_chars

ENABLE_EMAIL_DELIVERY = settings.enable_email_delivery
EMAIL_FROM = settings.email_from
EMAIL_TO = settings.email_to
EMAIL_APP_PASSWORD = settings.email_app_password

SMTP_HOST = settings.smtp_host
SMTP_PORT = settings.smtp_port
SMTP_USE_SSL = settings.smtp_use_ssl
SMTP_USERNAME = settings.smtp_username
SMTP_PASSWORD = settings.smtp_password

EMAIL_HTML_TEMPLATE_PATH = settings.email_html_template_path
EMAIL_TEXT_TEMPLATE_PATH = settings.email_text_template_path
YOUTUBE_CHANNEL_MAP = settings.youtube_settings().channels
