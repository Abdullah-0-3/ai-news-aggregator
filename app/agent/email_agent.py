from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Dict, List


class EmailAgent:
    def __init__(self, html_template_path: str, text_template_path: str) -> None:
        self.html_template_path = Path(html_template_path)
        self.text_template_path = Path(text_template_path)
        self.html_template = self._read_template(
            self.html_template_path,
            default=(
                "<html><body><h2>AI News - {date}</h2><ul>{items_html}</ul></body></html>"
            ),
        )
        self.text_template = self._read_template(
            self.text_template_path,
            default=(
                "AI News - {date}\n\n{items_text}"
            ),
        )

    def _read_template(self, path: Path, default: str) -> str:
        if not path.exists():
            return default
        return path.read_text(encoding="utf-8", errors="ignore")

    def _build_items_html(self, digests: List[Dict[str, str]]) -> str:
        rows = []
        for item in digests:
            source = str(item.get("source", "")).lower()
            summary = (item.get("summary") or "").strip()
            if not summary or summary.lower() == "[transcript not available]":
                summary = f"Quick take: {item.get('title', '')}"
            cta = "Watch YouTube Video" if source == "youtube" else "Read more"
            rows.append(
                """
<li style=\"margin-bottom:16px;\">
  <h3 style=\"margin:0 0 6px 0; font-size:16px;\">{title}</h3>
  <p style=\"margin:0 0 8px 0; color:#3b3b3b;\">{summary}</p>
  <p style=\"margin:0; font-size:13px; color:#6b6b6b;\">Source: {source} | Score: {score}</p>
  <a href=\"{url}\" style=\"display:inline-block; margin-top:8px; color:#0b57d0;\">{cta}</a>
</li>
""".format(
                    title=item.get("title", ""),
                    summary=summary,
                    source=source.upper(),
                    score=item.get("relevance_score", ""),
                    url=item.get("url", ""),
                    cta=cta,
                )
            )
        return "\n".join(rows)

    def _build_items_text(self, digests: List[Dict[str, str]]) -> str:
        rows = []
        for idx, item in enumerate(digests, start=1):
            source = str(item.get("source", "")).lower()
            summary = (item.get("summary") or "").strip()
            if not summary or summary.lower() == "[transcript not available]":
                summary = f"Quick take: {item.get('title', '')}"
            link_label = "YouTube Video" if source == "youtube" else "Article"
            rows.append(
                (
                    f"{idx}. {item.get('title', '')}\n"
                    f"   Source: {source.upper()} | Score: {item.get('relevance_score', '')}\n"
                    f"   Summary: {summary}\n"
                    f"   {link_label}: {item.get('url', '')}\n"
                )
            )
        return "\n".join(rows)

    def build_email(self, digests: List[Dict[str, str]]) -> Dict[str, str]:
        today = datetime.now().strftime("%Y-%m-%d")
        subject = f"AI News - {today}"

        items_html = self._build_items_html(digests)
        items_text = self._build_items_text(digests)

        html = self.html_template.format(date=today, items_html=items_html)
        text = self.text_template.format(date=today, items_text=items_text)

        return {
            "subject": subject,
            "html": html,
            "text": text,
        }
