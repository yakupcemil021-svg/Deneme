# CLAUDE.md

Bu dosya, bu depo üzerinde çalışan yapay zeka asistanlarına rehberlik etmek için hazırlanmıştır.

---

## Depoya Genel Bakış

**Proje:** Türkiye Suç Haritası
**Amaç:** Türk haber sitelerinin RSS beslemelerini gerçek zamanlı olarak tarayıp suç türüne ve konuma göre sınıflandıran, interaktif harita üzerinde görselleştiren bir web uygulaması.
**Veri Kaynağı:** Haber RSS beslemeleri (resmi istatistik **değil**)

---

## Teknoloji Yığını

| Katman | Teknoloji |
|---|---|
| Backend API | Python 3.11+, FastAPI |
| Veritabanı | SQLite (aiosqlite) — opsiyonel PostgreSQL |
| ORM | SQLAlchemy 2.x (async) |
| RSS Scraper | feedparser + httpx + BeautifulSoup4 |
| NLP | Anahtar kelime tabanlı Türkçe sınıflandırıcı + rapidfuzz |
| Zamanlayıcı | APScheduler |
| Frontend | Vanilla JS + Leaflet.js + Chart.js |

---

## Proje Yapısı

```
Deneme/
├── backend/
│   ├── app/
│   │   ├── main.py               # FastAPI uygulaması + lifespan
│   │   ├── config.py             # Pydantic ayarları (.env)
│   │   ├── database.py           # SQLAlchemy engine + session
│   │   ├── models.py             # ORM modelleri
│   │   ├── schemas.py            # Pydantic şemaları
│   │   ├── nlp/
│   │   │   ├── crime_classifier.py   # Türkçe suç sınıflandırıcı
│   │   │   ├── location_extractor.py # İl/ilçe/mahalle çıkarıcı
│   │   │   └── deduplicator.py       # Haber tekrar tespiti
│   │   ├── scraper/
│   │   │   ├── sources.py        # Haber kaynağı tanımları
│   │   │   ├── rss_reader.py     # Asenkron RSS okuyucu
│   │   │   └── scheduler.py      # Ana scrape döngüsü
│   │   └── api/
│   │       ├── crimes.py         # Suç olayı endpoint'leri
│   │       ├── stats.py          # İstatistik endpoint'leri
│   │       └── locations.py      # İl/ilçe endpoint'leri
│   ├── requirements.txt
│   └── run.py                    # Geliştirme sunucusu
├── frontend/
│   ├── index.html                # Tek sayfalık uygulama
│   ├── css/style.css             # Koyu tema arayüzü
│   └── js/app.js                 # Harita + dashboard mantığı
├── .env.example
└── CLAUDE.md                     # Bu dosya
```

---

## Geliştirme Ortamı Kurulumu

```bash
# 1. Bağımlılıkları kur
cd backend
pip install -r requirements.txt

# 2. Ortam değişkenlerini ayarla
cp ../.env.example ../.env
# .env dosyasını düzenle (isteğe bağlı)

# 3. Sunucuyu başlat
python run.py
# → http://localhost:8000  (hem API hem frontend buradan)
```

Sunucu ilk çalıştığında:
1. Veritabanı tablolarını otomatik oluşturur
2. Haber kaynaklarını veritabanına yazar
3. İlk RSS scrape'ini arka planda başlatır
4. Her 30 dakikada bir yeni haber çeker

---

## API Endpoint'leri

| Yöntem | Yol | Açıklama |
|---|---|---|
| GET | `/api/crimes/` | Filtreli olay listesi |
| GET | `/api/crimes/heatmap` | Isı haritası noktaları |
| GET | `/api/crimes/types` | Suç türü tanımları |
| GET | `/api/crimes/recent` | Son haberler |
| POST | `/api/crimes/report` | Kullanıcı bildirimi |
| GET | `/api/stats/overview` | Türkiye geneli özet |
| GET | `/api/stats/province/{il}` | İl istatistikleri |
| GET | `/api/stats/district/{il}/{ilçe}` | İlçe istatistikleri |
| GET | `/api/locations/provinces` | 81 il listesi |
| GET | `/api/locations/districts/{il}` | İlçe listesi |
| POST | `/api/scrape-now` | Manuel scrape tetikle |
| GET | `/api/health` | Sağlık kontrolü |

---

## NLP Pipeline — Nasıl Çalışır

```
RSS Haberi
    │
    ▼
crime_classifier.py
    │  Başlık + içerikte anahtar kelime ara
    │  12 suç kategorisi (cinayet, hırsızlık, uyuşturucu…)
    │  Başlık eşleşmesi = 2x ağırlık
    ▼
location_extractor.py
    │  81 il ismi regex ile ara
    │  Bilinen ilçe listesiyle eşleştir
    │  "X mahallesi" / "X semti" pattern'i
    ▼
deduplicator.py
    │  Son 500 başlıkla token_sort_ratio karşılaştır
    │  %82 benzerlik üzeri → kopya, atla
    ▼
Veritabanına Yaz (CrimeEvent)
```

---

## Önemli Kurallar (AI Asistanlar İçin)

### Kod Değişikliklerinde
- NLP eşik değerlerini (`weight`, `DEDUP_SIMILARITY_THRESHOLD`) değiştirmeden önce etkisini test et
- Yeni haber kaynağı eklemek için yalnızca `scraper/sources.py`'yi düzenle
- Yeni suç kategorisi için yalnızca `nlp/crime_classifier.py`'deki `CRIME_PATTERNS` sözlüğüne ekle
- Veritabanı şemasını değiştirirsen migration yaz (Alembic önerilir)

### Veri Güvenilirliği
- Veriler haber kaynaklıdır; kullanıcıya her zaman bu uyarıyı göster
- Resmi kaynak verisi gibi sunma
- Kullanıcı bildirimlerini (`UserReport`) otomatik doğrulama; `verified=False` varsayılan

### Güvenlik
- API'ye rate limiting eklemeden üretime alma
- `UserReport.description` alanında XSS riski — frontend'de her zaman `textContent` kullan, `innerHTML` değil
- `.env` dosyasını asla commit etme; yalnızca `.env.example` commit'lenir

### Git İşlemleri
- Her zaman `claude/add-claude-documentation-dMIMr` dalına push et
- `main` dalına doğrudan push etme

---

## Bilinen Kısıtlamalar

- Mahalle/sokak bazlı veri nadir; çoğu olay il koordinatlarında görünür
- Küçük suçlar (kapkaç, gürültü) haberlere az yansır → veri eksik olabilir
- Aynı olayın farklı sitedeki kopyaları %100 filtrelenemiyor (NLP limiti)
- Resmi 911/polis veritabanı bağlantısı yok (Türkiye'de kapalı)

---

*Son güncelleme: 16 Mart 2026*
