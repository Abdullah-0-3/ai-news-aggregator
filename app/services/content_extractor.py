from __future__ import annotations

from html import unescape
from html.parser import HTMLParser
from typing import List
from urllib.request import Request, urlopen


class _MinimalHTMLToMarkdown(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.lines: List[str] = []
        self.current: List[str] = []

    def handle_data(self, data: str) -> None:  # type: ignore[override]
        text = unescape(data).strip()
        if text:
            self.current.append(text)

    def handle_endtag(self, tag: str) -> None:  # type: ignore[override]
        tag = tag.lower()
        if not self.current:
            return

        text = " ".join(self.current).strip()
        self.current = []
        if not text:
            return

        if tag == "h1":
            self.lines.append(f"# {text}")
        elif tag == "h2":
            self.lines.append(f"## {text}")
        elif tag == "h3":
            self.lines.append(f"### {text}")
        elif tag == "li":
            self.lines.append(f"- {text}")
        elif tag in {"p", "article", "section", "div"}:
            self.lines.append(text)


def url_to_markdown(url: str, char_limit: int = 3000) -> str:
    request = Request(
        url,
        headers={
            "User-Agent": "ai-news-aggregator/0.1",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        },
    )

    with urlopen(request, timeout=20) as response:
        html = response.read().decode("utf-8", errors="ignore")

    parser = _MinimalHTMLToMarkdown()
    parser.feed(html)
    markdown = "\n\n".join(line for line in parser.lines if line.strip())
    return markdown[:char_limit].strip()
