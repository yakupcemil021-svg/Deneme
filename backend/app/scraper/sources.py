"""
Türk haber kaynaklarının tanımları.
Ulusal ve yerel gazeteler + haber ajansları.
"""
from dataclasses import dataclass
from typing import Optional, List


@dataclass
class NewsSourceDef:
    name: str
    rss_url: str
    website: str
    source_type: str          # "national" | "local"
    province_focus: Optional[str] = None   # yerel kaynak için


NEWS_SOURCES: List[NewsSourceDef] = [
    # ── Ulusal Kaynaklar ────────────────────────────────────────────────────
    NewsSourceDef(
        name="Hürriyet",
        rss_url="https://www.hurriyet.com.tr/rss/gundem",
        website="https://www.hurriyet.com.tr",
        source_type="national",
    ),
    NewsSourceDef(
        name="Sabah",
        rss_url="https://www.sabah.com.tr/rss/gundem.xml",
        website="https://www.sabah.com.tr",
        source_type="national",
    ),
    NewsSourceDef(
        name="Milliyet",
        rss_url="https://www.milliyet.com.tr/rss/rssNew/gundemRss.xml",
        website="https://www.milliyet.com.tr",
        source_type="national",
    ),
    NewsSourceDef(
        name="NTV",
        rss_url="https://www.ntv.com.tr/gundem.rss",
        website="https://www.ntv.com.tr",
        source_type="national",
    ),
    NewsSourceDef(
        name="CNN Türk",
        rss_url="https://www.cnnturk.com/feed/rss/guncel/news",
        website="https://www.cnnturk.com",
        source_type="national",
    ),
    NewsSourceDef(
        name="İHA",
        rss_url="https://www.iha.com.tr/rss/",
        website="https://www.iha.com.tr",
        source_type="national",
    ),
    NewsSourceDef(
        name="DHA",
        rss_url="https://www.dha.com.tr/rss",
        website="https://www.dha.com.tr",
        source_type="national",
    ),
    NewsSourceDef(
        name="Haberler.com",
        rss_url="https://www.haberler.com/rss/",
        website="https://www.haberler.com",
        source_type="national",
    ),
    NewsSourceDef(
        name="Son Dakika",
        rss_url="https://www.sondakika.com/rss/haber-guncel/",
        website="https://www.sondakika.com",
        source_type="national",
    ),
    NewsSourceDef(
        name="Sözcü",
        rss_url="https://www.sozcu.com.tr/feeds/gundem.xml",
        website="https://www.sozcu.com.tr",
        source_type="national",
    ),
    # ── Yerel Kaynaklar ─────────────────────────────────────────────────────
    NewsSourceDef(
        name="Ankara Haber",
        rss_url="https://www.ankarahaber.com/rss",
        website="https://www.ankarahaber.com",
        source_type="local",
        province_focus="Ankara",
    ),
    NewsSourceDef(
        name="Bursa Hakimiyet",
        rss_url="https://www.bursahakimiyet.com.tr/rss/",
        website="https://www.bursahakimiyet.com.tr",
        source_type="local",
        province_focus="Bursa",
    ),
    NewsSourceDef(
        name="Antalya Haber",
        rss_url="https://www.antalyahaber.com/rss",
        website="https://www.antalyahaber.com",
        source_type="local",
        province_focus="Antalya",
    ),
    NewsSourceDef(
        name="Kocaeli Gazetesi",
        rss_url="https://www.kocaeligazetesi.com.tr/rss",
        website="https://www.kocaeligazetesi.com.tr",
        source_type="local",
        province_focus="Kocaeli",
    ),
    NewsSourceDef(
        name="Samsun Haber",
        rss_url="https://www.samsunhaber.com/rss",
        website="https://www.samsunhaber.com",
        source_type="local",
        province_focus="Samsun",
    ),
]
