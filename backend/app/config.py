from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./suc_haritasi.db"
    NOMINATIM_USER_AGENT: str = "suc-haritasi-tr/1.0"
    SCRAPER_INTERVAL_MINUTES: int = 30
    MAX_NEWS_AGE_DAYS: int = 30
    DEDUP_SIMILARITY_THRESHOLD: float = 0.80
    CORS_ORIGINS: list = ["*"]

    class Config:
        env_file = ".env"


settings = Settings()
