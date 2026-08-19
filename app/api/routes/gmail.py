from fastapi import APIRouter

from app.services.gmail_service import gmail_service

router = APIRouter(prefix="/gmail", tags=["Gmail"])


@router.get("/status")
async def gmail_status():
    return gmail_service.status()


@router.get("/search")
async def search_gmail(query: str = "", max_results: int = 20):
    return {"emails": gmail_service.search(query, max_results)}


@router.get("/important")
async def important_gmail(max_results: int = 20):
    return {"emails": gmail_service.search("in:inbox newer_than:14d", max_results)}
