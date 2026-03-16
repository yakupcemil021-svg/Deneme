from sqlalchemy import (
    Column, Integer, String, Float, Boolean,
    DateTime, Date, Text, ForeignKey
)
from sqlalchemy.orm import relationship
from datetime import datetime

from .database import Base


class NewsSource(Base):
    __tablename__ = "news_sources"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    rss_url = Column(String(500))
    website = Column(String(200))
    source_type = Column(String(20))   # "national" | "local"
    province_focus = Column(String(50))
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    articles = relationship("RawArticle", back_populates="source")


class RawArticle(Base):
    __tablename__ = "raw_articles"

    id = Column(Integer, primary_key=True)
    url = Column(String(1000), unique=True, nullable=False)
    title = Column(Text, nullable=False)
    content = Column(Text)
    published_at = Column(DateTime)
    source_id = Column(Integer, ForeignKey("news_sources.id"))
    scraped_at = Column(DateTime, default=datetime.utcnow)
    processed = Column(Boolean, default=False)
    is_duplicate = Column(Boolean, default=False)

    source = relationship("NewsSource", back_populates="articles")
    crime_event = relationship("CrimeEvent", back_populates="article", uselist=False)


class CrimeEvent(Base):
    __tablename__ = "crime_events"

    id = Column(Integer, primary_key=True)
    article_id = Column(Integer, ForeignKey("raw_articles.id"))

    crime_type = Column(String(50), nullable=False)
    crime_label = Column(String(100))

    province = Column(String(50))       # İl
    district = Column(String(50))       # İlçe
    neighborhood = Column(String(100))  # Mahalle
    address_raw = Column(Text)

    latitude = Column(Float)
    longitude = Column(Float)
    geocoded = Column(Boolean, default=False)

    event_date = Column(Date)
    confidence = Column(Float, default=0.0)

    source_url = Column(Text)
    source_name = Column(String(100))
    title = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    article = relationship("RawArticle", back_populates="crime_event")


class UserReport(Base):
    __tablename__ = "user_reports"

    id = Column(Integer, primary_key=True)
    crime_type = Column(String(50), nullable=False)
    description = Column(Text)
    province = Column(String(50))
    district = Column(String(50))
    neighborhood = Column(String(100))
    latitude = Column(Float)
    longitude = Column(Float)
    reported_at = Column(DateTime, default=datetime.utcnow)
    verified = Column(Boolean, default=False)
