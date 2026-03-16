from fastapi import APIRouter

from ..nlp.location_extractor import DISTRICTS, PROVINCE_COORDS, PROVINCES

router = APIRouter(prefix="/api/locations", tags=["locations"])


@router.get("/provinces")
async def list_provinces():
    return {"provinces": sorted(PROVINCES)}


@router.get("/districts/{province}")
async def list_districts(province: str):
    return {
        "province": province,
        "districts": sorted(DISTRICTS.get(province, [])),
    }


@router.get("/coords/{province}")
async def province_coords(province: str):
    coords = PROVINCE_COORDS.get(province)
    if not coords:
        return {"error": "İl bulunamadı"}
    return {"province": province, "lat": coords[0], "lng": coords[1]}
