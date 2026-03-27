from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


class RankingAgent:
    def __init__(
        self,
        preference_prompt_path: str,
        ranking_prompt_template_path: str,
        gemini_api_key: str,
        top_k: int = 3,
        model_name: str = "gemini-1.5-flash",
        max_article_chars: int = 3000,
    ) -> None:
        self.preference_prompt_path = Path(preference_prompt_path)
        self.ranking_prompt_template_path = Path(ranking_prompt_template_path)
        self.top_k = top_k
        self.model_name = model_name
        self.max_article_chars = max_article_chars
        self.preference_text = self._load_preferences()
        self.prompt_template = self._load_prompt_template()
        self.gemini_api_key = gemini_api_key

    def _get_gemini_client(self) -> Optional[Dict[str, Any]]:
        if not self.gemini_api_key:
            return None

        # Preferred SDK (google-genai).
        try:
            from google import genai

            client = genai.Client(api_key=self.gemini_api_key)
            return {"mode": "new", "client": client}
        except Exception:
            pass

        # Backward-compatible fallback.
        try:
            import google.generativeai as genai

            genai.configure(api_key=self.gemini_api_key)
            return {"mode": "legacy", "client": genai.GenerativeModel(self.model_name)}
        except Exception:
            return None

    def _load_preferences(self) -> str:
        if not self.preference_prompt_path.exists():
            return ""
        return self.preference_prompt_path.read_text(encoding="utf-8", errors="ignore")

    def _load_prompt_template(self) -> str:
        if not self.ranking_prompt_template_path.exists():
            return "{preferences}\n\n{article_block}"
        return self.ranking_prompt_template_path.read_text(encoding="utf-8", errors="ignore")

    def _compute_recency_component(self, item: Dict[str, str], hours: int) -> float:
        # Recency adds up to +2 points on top of AI relevance.
        # This helps tie-breaking while keeping preference relevance dominant.
        recency_component = 0.0
        published_at = item.get("published_at")
        if published_at:
            try:
                if isinstance(published_at, datetime):
                    dt = published_at
                else:
                    dt = datetime.fromisoformat(str(published_at).replace("Z", "+00:00"))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=UTC)
                age_hours = max(0.0, (datetime.now(UTC) - dt).total_seconds() / 3600)
                recency_component = max(0.0, 2.0 * (1.0 - (age_hours / max(hours, 1))))
            except Exception:
                recency_component = 0.5
        else:
            recency_component = 0.5

        return recency_component

    def _fallback_score(self, item: Dict[str, str], hours: int) -> float:
        # Fallback if Gemini is unavailable: minimal deterministic score.
        title_len = len((item.get("title") or "").strip())
        article_len = len((item.get("article") or "").strip())
        base = 2.0
        if title_len > 0:
            base += 1.0
        if article_len > 200:
            base += 1.5
        if article_len > 1000:
            base += 1.0

        score = base + self._compute_recency_component(item, hours)
        return round(min(10.0, score), 2)

    def _build_llm_prompt(self, item: Dict[str, str], hours: int) -> str:
        title = item.get("title", "")
        url = item.get("url", "")
        published_at = item.get("published_at", "")
        article = (item.get("article", "") or "")[: self.max_article_chars]

        article_block = (
            f"Lookback hours: {hours}\n"
            f"Title: {title}\n"
            f"URL: {url}\n"
            f"Published At: {published_at}\n"
            f"Content: {article}\n"
        )

        return self.prompt_template.format(
            preferences=self.preference_text,
            article_block=article_block,
        )

    def _parse_json_response(self, text: str) -> Optional[Dict[str, str]]:
        cleaned = text.strip()

        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            cleaned = cleaned.replace("json", "", 1).strip()

        try:
            parsed = json.loads(cleaned)
            return parsed if isinstance(parsed, dict) else None
        except Exception:
            return None

    def _rank_with_gemini(self, item: Dict[str, str], hours: int) -> Dict[str, str]:
        client_info = self._get_gemini_client()
        if client_info is None:
            return {
                "relevance_score": str(self._fallback_score(item, hours)),
                "summary": self._build_summary(item.get("article") or item.get("title") or ""),
                "reasoning": "Gemini unavailable; used fallback scorer.",
            }

        prompt = self._build_llm_prompt(item, hours)

        try:
            response_text = ""

            if client_info["mode"] == "new":
                response = client_info["client"].models.generate_content(
                    model=self.model_name,
                    contents=prompt,
                )
                response_text = getattr(response, "text", "") or ""
            else:
                response = client_info["client"].generate_content(prompt)
                response_text = getattr(response, "text", "") or ""
            parsed = self._parse_json_response(response_text)

            if not parsed:
                return {
                    "relevance_score": str(self._fallback_score(item, hours)),
                    "summary": self._build_summary(item.get("article") or item.get("title") or ""),
                    "reasoning": "Gemini response parse failed; used fallback scorer.",
                }

            llm_score = float(parsed.get("relevance_score", 0.0))
            llm_score = max(0.0, min(10.0, llm_score))
            final_score = min(10.0, llm_score + self._compute_recency_component(item, hours))

            summary = str(parsed.get("summary") or "").strip()
            if not summary:
                summary = self._build_summary(item.get("article") or item.get("title") or "")

            reasoning = str(parsed.get("reasoning") or "").strip()

            return {
                "relevance_score": str(round(final_score, 2)),
                "summary": summary,
                "reasoning": reasoning,
            }
        except Exception:
            return {
                "relevance_score": str(self._fallback_score(item, hours)),
                "summary": self._build_summary(item.get("article") or item.get("title") or ""),
                "reasoning": "Gemini request failed; used fallback scorer.",
            }

    def _build_summary(self, text: str, limit: int = 280) -> str:
        clean = " ".join(text.split())
        if len(clean) <= limit:
            return clean
        return clean[: limit - 3].rstrip() + "..."

    def rank_top(self, items: List[Dict[str, str]], hours: int = 24) -> List[Dict[str, str]]:
        ranked: List[Dict[str, str]] = []

        for item in items:
            decision = self._rank_with_gemini(item, hours=hours)
            ranked.append(
                {
                    "source": item.get("source", ""),
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "summary": decision.get("summary", ""),
                    "relevance_score": float(decision.get("relevance_score", 0.0)),
                    "published_at": item.get("published_at"),
                    "reasoning": decision.get("reasoning", ""),
                }
            )

        ranked.sort(key=lambda x: x["relevance_score"], reverse=True)
        return ranked[: self.top_k]
