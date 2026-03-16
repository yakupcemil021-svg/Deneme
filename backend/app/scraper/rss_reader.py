"""
RSS beslemelerinden haber çeken asenkron okuyucu.
HTML temizleme ve tarih ayrıştırma dahil.
"""
import logging
from typing import List, Dict, Optional
from datetime import datetime

import feedparser
import httpx
from bs4 import BeautifulSoup
from dateutil import parser as dateparser

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; SucHaritasiBot/1.0; "
        "+https://github.com/yakupcemil021-svg/Deneme)"
    )
}


class RSSReader:
    def __init__(self, timeout: int = 20):
        self.timeout = timeout

    async def _fetch_raw(self, url: str) -> Optional[str]:
        try:
            async with httpx.AsyncClient(
                timeout=self.timeout,
                headers=HEADERS,
                follow_redirects=True,
            ) as client:
                response = await client.get(url)
                response.raise_for_status()
                return response.text
        except Exception as exc:
            logger.warning("RSS alınamadı %s: %s", url, exc)
            return None

    @staticmethod
    def _clean_html(raw: str) -> str:
        if not raw:
            return ""
        soup = BeautifulSoup(raw, "lxml")
        return soup.get_text(separator=" ", strip=True)

    @staticmethod
    def _parse_date(value: str) -> Optional[datetime]:
        if not value:
            return None
        try:
            return dateparser.parse(value)
        except Exception:
            return None

    async def get_articles(self, rss_url: str) -> List[Dict]:
        """RSS besleme URL'sinden makale listesi döndürür."""
        raw = await self._fetch_raw(rss_url)
        if not raw:
            return []

        feed = feedparser.parse(raw)
        articles: List[Dict] = []

        for entry in feed.entries:
            title = self._clean_html(entry.get("title", "")).strip()
            if not title:
                continue

            url = entry.get("link", "").strip()
            if not url:
                continue

            # İçerik: summary > description > content
            content_raw = (
                entry.get("summary")
                or entry.get("description")
                or (
                    entry.get("content", [{}])[0].get("value")
                    if entry.get("content")
                    else ""
                )
                or ""
            )
            content = self._clean_html(content_raw)

            # Tarih
            date_str = (
                entry.get("published")
                or entry.get("updated")
                or ""
            )
            published = self._parse_date(date_str) or datetime.utcnow()

            articles.append({
                "title": title,
                "content": content[:2000],   # bellek tasarrufu
                "url": url,
                "published_at": published,
            })

        return articles
