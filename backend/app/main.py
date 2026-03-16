"""
Türkiye Suç Haritası — Ana Uygulama
Haber kaynaklı, gerçek zamanlı suç istatistikleri.
"""
import asyncio
import logging
import os
from contextlib import asynccontextmanager

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .api import crimes, locations, stats
from .config import settings
from .database import init_db
from .scraper.scheduler import scrape_all_sources, seed_sources

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler(timezone="Europe/Istanbul")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Başlatma ──────────────────────────────────────────────────────────
    await init_db()
    await seed_sources()

    scheduler.add_job(
        scrape_all_sources,
        IntervalTrigger(minutes=settings.SCRAPER_INTERVAL_MINUTES),
        id="rss_scraper",
        replace_existing=True,
        max_instances=1,
    )
    scheduler.start()
    logger.info(
        "Zamanlayıcı başlatıldı. Scrape aralığı: %d dakika",
        settings.SCRAPER_INTERVAL_MINUTES,
    )

    # İlk scrape'i arka planda çalıştır
    asyncio.create_task(scrape_all_sources())

    yield

    # ── Kapatma ───────────────────────────────────────────────────────────
    scheduler.shutdown(wait=False)
    logger.info("Uygulama kapatıldı.")


app = FastAPI(
    title="Türkiye Suç Haritası API",
    description=(
        "Haber kaynaklı gerçek zamanlı suç istatistikleri. "
        "Veriler yalnızca haberlere dayanır; resmi istatistik değildir."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(crimes.router)
app.include_router(stats.router)
app.include_router(locations.router)


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "message": "Türkiye Suç Haritası çalışıyor",
        "scraper_interval_min": settings.SCRAPER_INTERVAL_MINUTES,
    }


@app.post("/api/scrape-now")
async def trigger_scrape():
    """Manuel scrape tetikleyici (geliştirme/test için)."""
    asyncio.create_task(scrape_all_sources())
    return {"message": "Scrape başlatıldı"}


# ── Statik Frontend Dosyaları ─────────────────────────────────────────────────
_frontend_dir = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "frontend",
)
if os.path.isdir(_frontend_dir):
    app.mount("/", StaticFiles(directory=_frontend_dir, html=True), name="frontend")
