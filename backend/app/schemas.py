from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime, date


class CrimeEventResponse(BaseModel):
    id: int
    crime_type: str
    crime_label: Optional[str]
    province: Optional[str]
    district: Optional[str]
    neighborhood: Optional[str]
    latitude: Optional[float]
    longitude: Optional[float]
    event_date: Optional[date]
    source_url: Optional[str]
    source_name: Optional[str]
    title: Optional[str]
    confidence: float
    created_at: datetime

    class Config:
        from_attributes = True


class HeatmapPoint(BaseModel):
    lat: float
    lng: float
    weight: float
    crime_type: str


class UserReportCreate(BaseModel):
    crime_type: str
    description: Optional[str] = None
    province: Optional[str] = None
    district: Optional[str] = None
    neighborhood: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class UserReportResponse(BaseModel):
    id: int
    crime_type: str
    description: Optional[str]
    province: Optional[str]
    district: Optional[str]
    neighborhood: Optional[str]
    reported_at: datetime

    class Config:
        from_attributes = True
