from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models import CrimeEvent

router = APIRouter(prefix="/api/stats", tags=["stats"])


@router.get("/overview")
async def overview(
    days: int = Query(7, ge=1, le=30),
    db: AsyncSession = Depends(get_db),
):
    """Türkiye geneli özet istatistikler."""
    since = datetime.utcnow() - timedelta(days=days)

    total = (await db.execute(
        select(func.count(CrimeEvent.id)).where(CrimeEvent.created_at >= since)
    )).scalar()

    top_provinces = (await db.execute(
        select(CrimeEvent.province, func.count(CrimeEvent.id).label("cnt"))
        .where(and_(CrimeEvent.province.isnot(None), CrimeEvent.created_at >= since))
        .group_by(CrimeEvent.province)
        .order_by(func.count(CrimeEvent.id).desc())
        .limit(10)
    )).all()

    crime_types = (await db.execute(
        select(CrimeEvent.crime_type, CrimeEvent.crime_label,
               func.count(CrimeEvent.id).label("cnt"))
        .where(CrimeEvent.created_at >= since)
        .group_by(CrimeEvent.crime_type, CrimeEvent.crime_label)
        .order_by(func.count(CrimeEvent.id).desc())
    )).all()

    # Günlük trend
    daily = (await db.execute(
        select(func.date(CrimeEvent.event_date), func.count(CrimeEvent.id))
        .where(and_(
            CrimeEvent.event_date.isnot(None),
            CrimeEvent.created_at >= since,
        ))
        .group_by(func.date(CrimeEvent.event_date))
        .order_by(func.date(CrimeEvent.event_date))
    )).all()

    return {
        "total_events": total,
        "period_days": days,
        "top_provinces": {p: c for p, c in top_provinces if p},
        "crime_types": {
            ct: {"label": cl, "count": c}
            for ct, cl, c in crime_types
        },
        "daily_trend": {str(d): c for d, c in daily if d},
        "last_updated": datetime.utcnow(),
    }


@router.get("/province/{province}")
async def province_stats(
    province: str,
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """Seçilen ile ait istatistikler."""
    since = datetime.utcnow() - timedelta(days=days)
    base = and_(CrimeEvent.province == province, CrimeEvent.created_at >= since)

    total = (await db.execute(
        select(func.count(CrimeEvent.id)).where(base)
    )).scalar()

    by_type = (await db.execute(
        select(CrimeEvent.crime_type, CrimeEvent.crime_label,
               func.count(CrimeEvent.id).label("cnt"))
        .where(base)
        .group_by(CrimeEvent.crime_type, CrimeEvent.crime_label)
        .order_by(func.count(CrimeEvent.id).desc())
    )).all()

    by_district = (await db.execute(
        select(CrimeEvent.district, func.count(CrimeEvent.id).label("cnt"))
        .where(and_(base, CrimeEvent.district.isnot(None)))
        .group_by(CrimeEvent.district)
        .order_by(func.count(CrimeEvent.id).desc())
        .limit(15)
    )).all()

    daily = (await db.execute(
        select(func.date(CrimeEvent.event_date), func.count(CrimeEvent.id))
        .where(and_(base, CrimeEvent.event_date.isnot(None)))
        .group_by(func.date(CrimeEvent.event_date))
        .order_by(func.date(CrimeEvent.event_date))
        .limit(30)
    )).all()

    return {
        "province": province,
        "total_events": total,
        "period_days": days,
        "by_type": {ct: {"label": cl, "count": c} for ct, cl, c in by_type},
        "by_district": {d: c for d, c in by_district if d},
        "daily_trend": {str(d): c for d, c in daily if d},
        "last_updated": datetime.utcnow(),
    }


@router.get("/district/{province}/{district}")
async def district_stats(
    province: str,
    district: str,
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """Seçilen ilçeye ait istatistikler."""
    since = datetime.utcnow() - timedelta(days=days)
    base = and_(
        CrimeEvent.province == province,
        CrimeEvent.district == district,
        CrimeEvent.created_at >= since,
    )

    total = (await db.execute(
        select(func.count(CrimeEvent.id)).where(base)
    )).scalar()

    by_type = (await db.execute(
        select(CrimeEvent.crime_type, CrimeEvent.crime_label,
               func.count(CrimeEvent.id).label("cnt"))
        .where(base)
        .group_by(CrimeEvent.crime_type, CrimeEvent.crime_label)
        .order_by(func.count(CrimeEvent.id).desc())
    )).all()

    recent_events = (await db.execute(
        select(CrimeEvent.title, CrimeEvent.crime_label, CrimeEvent.event_date,
               CrimeEvent.source_url, CrimeEvent.source_name)
        .where(base)
        .order_by(CrimeEvent.event_date.desc())
        .limit(10)
    )).all()

    return {
        "province": province,
        "district": district,
        "total_events": total,
        "period_days": days,
        "by_type": {ct: {"label": cl, "count": c} for ct, cl, c in by_type},
        "recent_events": [
            {
                "title": r.title,
                "crime_label": r.crime_label,
                "event_date": str(r.event_date) if r.event_date else None,
                "source_url": r.source_url,
                "source_name": r.source_name,
            }
            for r in recent_events
        ],
        "last_updated": datetime.utcnow(),
    }
