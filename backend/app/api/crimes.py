from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models import CrimeEvent, UserReport
from ..nlp.crime_classifier import get_all_crime_types
from ..schemas import CrimeEventResponse, HeatmapPoint, UserReportCreate, UserReportResponse

router = APIRouter(prefix="/api/crimes", tags=["crimes"])


@router.get("/", response_model=List[CrimeEventResponse])
async def list_crimes(
    province: Optional[str] = None,
    district: Optional[str] = None,
    crime_type: Optional[str] = None,
    days: int = Query(30, ge=1, le=365),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    """Filtrelenebilir suç olayı listesi."""
    since = datetime.utcnow() - timedelta(days=days)
    filters = [CrimeEvent.created_at >= since]

    if province:
        filters.append(CrimeEvent.province == province)
    if district:
        filters.append(CrimeEvent.district == district)
    if crime_type:
        filters.append(CrimeEvent.crime_type == crime_type)

    result = await db.execute(
        select(CrimeEvent)
        .where(and_(*filters))
        .order_by(CrimeEvent.created_at.desc())
        .limit(limit)
    )
    return result.scalars().all()


@router.get("/heatmap", response_model=List[HeatmapPoint])
async def heatmap(
    province: Optional[str] = None,
    crime_type: Optional[str] = None,
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """Harita için ısı haritası noktaları."""
    since = datetime.utcnow() - timedelta(days=days)
    filters = [
        CrimeEvent.created_at >= since,
        CrimeEvent.latitude.isnot(None),
        CrimeEvent.longitude.isnot(None),
    ]
    if province:
        filters.append(CrimeEvent.province == province)
    if crime_type:
        filters.append(CrimeEvent.crime_type == crime_type)

    rows = (await db.execute(
        select(
            CrimeEvent.latitude,
            CrimeEvent.longitude,
            CrimeEvent.crime_type,
            CrimeEvent.confidence,
        ).where(and_(*filters))
    )).all()

    return [
        HeatmapPoint(lat=r.latitude, lng=r.longitude,
                     weight=r.confidence or 0.5, crime_type=r.crime_type)
        for r in rows
    ]


@router.get("/types")
async def crime_types():
    """Tüm suç türleri ve renkleri."""
    return get_all_crime_types()


@router.get("/recent", response_model=List[CrimeEventResponse])
async def recent_crimes(
    limit: int = Query(15, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """En son eklenen olaylar."""
    result = await db.execute(
        select(CrimeEvent).order_by(CrimeEvent.created_at.desc()).limit(limit)
    )
    return result.scalars().all()


@router.post("/report", response_model=UserReportResponse)
async def submit_report(
    report: UserReportCreate,
    db: AsyncSession = Depends(get_db),
):
    """Kullanıcı bildirimi ekle (Citizen tarzı crowdsource)."""
    new_report = UserReport(**report.model_dump())
    db.add(new_report)
    await db.commit()
    await db.refresh(new_report)
    return new_report
