from fastapi import APIRouter

from app.services.system_service import system_service

router = APIRouter(prefix="/system", tags=["System"])


@router.get("/status")
async def system_status():
    return system_service.get_status()
