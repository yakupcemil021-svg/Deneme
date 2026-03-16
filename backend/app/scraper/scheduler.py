"""
Ana scraping döngüsü.
Tüm kaynaklardan haber çeker, NLP pipeline'dan geçirir, veritabanına yazar.
"""
import asyncio
import logging
from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import AsyncSessionLocal
from ..models import CrimeEvent, NewsSource, RawArticle
from ..nlp.crime_classifier import classify_crime
from ..nlp.location_extractor import extract_location, get_province_coords
from ..nlp.deduplicator import Deduplicator
from .rss_reader import RSSReader
from .sources import NEWS_SOURCES

logger = logging.getLogger(__name__)

_deduplicator = Deduplicator()
_rss_reader = RSSReader()


# ─── Kaynak Tohumlama ────────────────────────────────────────────────────────

async def seed_sources() -> None:
    """NEWS_SOURCES listesini veritabanına yazar (varsa atlar)."""
    async with AsyncSessionLocal() as db:
        for src in NEWS_SOURCES:
            existing = (await db.execute(
                select(NewsSource).where(NewsSource.rss_url == src.rss_url)
            )).scalar_one_or_none()

            if not existing:
                db.add(NewsSource(
                    name=src.name,
                    rss_url=src.rss_url,
                    website=src.website,
                    source_type=src.source_type,
                    province_focus=src.province_focus,
                ))
        await db.commit()
    logger.info("Haber kaynakları veritabanına yazıldı.")


# ─── Makale İşleme ───────────────────────────────────────────────────────────

async def _process_article(
    db: AsyncSession,
    article_data: dict,
    source: NewsSource,
    recent_titles: list,
) -> Optional[CrimeEvent]:
    """Tek bir makaleyi işler. Başarısızsa None döner."""

    url = article_data["url"]
    title = article_data["title"]
    published = article_data.get("published_at")

    # URL tekrar kontrolü
    if (await db.execute(
        select(RawArticle).where(RawArticle.url == url)
    )).scalar_one_or_none():
        return None

    # Başlık benzerliği ile tekrar tespiti
    if _deduplicator.is_duplicate(title, published, recent_titles):
        return None

    # Suç sınıflandırma
    crime_type, crime_label, confidence = classify_crime(
        title, article_data.get("content", "")
    )
    if not crime_type:
        return None   # suçla ilgisi yok

    # Konum çıkarma
    full_text = title + " " + article_data.get("content", "")
    loc = extract_location(full_text)

    # Yerel kaynak ise il bilgisini kaynaktan al
    if not loc.province and source.province_focus:
        loc.province = source.province_focus

    # Koordinat: il merkezi varsayılan olarak
    lat, lng = None, None
    if loc.province:
        coords = get_province_coords(loc.province)
        if coords:
            lat, lng = coords

    # Ham makale kaydet
    raw = RawArticle(
        url=url,
        title=title,
        content=article_data.get("content", "")[:3000],
        published_at=published,
        source_id=source.id,
        processed=True,
    )
    db.add(raw)
    await db.flush()   # id üret

    # Suç olayı kaydet
    event_date = published.date() if published else None
    event = CrimeEvent(
        article_id=raw.id,
        crime_type=crime_type,
        crime_label=crime_label,
        province=loc.province,
        district=loc.district,
        neighborhood=loc.neighborhood,
        address_raw=(loc.raw_text or "")[:300],
        latitude=lat,
        longitude=lng,
        geocoded=bool(lat),
        event_date=event_date,
        confidence=confidence,
        source_url=url,
        source_name=source.name,
        title=title,
    )
    db.add(event)
    await db.commit()

    recent_titles.append((title, published))
    return event


# ─── Ana Döngü ───────────────────────────────────────────────────────────────

async def scrape_all_sources() -> int:
    """Tüm aktif kaynaklardan haber çeker. Eklenen olay sayısını döndürür."""
    logger.info("Scrape başladı: %s", datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"))
    total_new = 0

    async with AsyncSessionLocal() as db:
        sources = (await db.execute(
            select(NewsSource).where(NewsSource.active == True)
        )).scalars().all()

        # Son 24 saatin başlıklarını hafızaya al (tekrar tespiti için)
        recent_rows = (await db.execute(
            select(RawArticle.title, RawArticle.published_at)
            .order_by(RawArticle.scraped_at.desc())
            .limit(500)
        )).all()
        recent_titles = [(row.title, row.published_at) for row in recent_rows]

        for source in sources:
            try:
                articles = await _rss_reader.get_articles(source.rss_url)
                logger.info("  %s → %d makale", source.name, len(articles))

                for art in articles:
                    try:
                        event = await _process_article(db, art, source, recent_titles)
                        if event:
                            total_new += 1
                    except Exception as exc:
                        logger.error("Makale işleme hatası: %s", exc)
                        await db.rollback()

            except Exception as exc:
                logger.error("Kaynak hatası [%s]: %s", source.name, exc)

    logger.info("Scrape bitti. Yeni olay: %d", total_new)
    return total_new
