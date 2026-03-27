from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()


def _as_int(name: str, default: int) -> int:
	raw = os.getenv(name)
	if raw is None:
		return default
	try:
		return int(raw)
	except ValueError:
		return default


def _as_bool(name: str, default: bool) -> bool:
	raw = os.getenv(name)
	if raw is None:
		return default
	return raw.strip().lower() in {"1", "true", "yes", "on"}


DEFAULT_LOOKBACK_HOURS = _as_int("DEFAULT_LOOKBACK_HOURS", 80)
ARTICLE_CHAR_LIMIT = _as_int("ARTICLE_CHAR_LIMIT", 3000)
DEFAULT_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///db.sqlite")
DIGEST_TOP_K = _as_int("DIGEST_TOP_K", 3)
USER_PREFERENCES_PROMPT_PATH = os.getenv("USER_PREFERENCES_PROMPT_PATH", "app/prompts/user_preferences.txt")
RANKING_PROMPT_TEMPLATE_PATH = os.getenv("RANKING_PROMPT_TEMPLATE_PATH", "app/prompts/ranking_prompt_template.txt")
DEFAULT_GEMINI_MODEL = os.getenv("DEFAULT_GEMINI_MODEL", "gemini-1.5-flash")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
RANKING_MAX_ARTICLE_CHARS = _as_int("RANKING_MAX_ARTICLE_CHARS", 3000)

ENABLE_EMAIL_DELIVERY = _as_bool("ENABLE_EMAIL_DELIVERY", True)
# Simple defaults for Gmail SMTP.
EMAIL_FROM = os.getenv("EMAIL_FROM", "")
EMAIL_TO = os.getenv("EMAIL_TO", "")
EMAIL_APP_PASSWORD = os.getenv("EMAIL_APP_PASSWORD", "")

# Advanced SMTP overrides (optional).
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = _as_int("SMTP_PORT", 465)
SMTP_USE_SSL = _as_bool("SMTP_USE_SSL", True)
SMTP_USERNAME = os.getenv("SMTP_USERNAME", EMAIL_FROM)
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", EMAIL_APP_PASSWORD)

EMAIL_HTML_TEMPLATE_PATH = os.getenv("EMAIL_HTML_TEMPLATE_PATH", "app/prompts/email_html_template.html")
EMAIL_TEXT_TEMPLATE_PATH = os.getenv("EMAIL_TEXT_TEMPLATE_PATH", "app/prompts/email_text_template.txt")
