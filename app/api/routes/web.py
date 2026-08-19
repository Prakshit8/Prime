from fastapi import APIRouter
from pydantic import BaseModel

from app.services.search_service import search_service

router = APIRouter(prefix="/web", tags=["Web"])


class WebpageRequest(BaseModel):
    url: str


@router.get("/search")
async def search_web(query: str, max_results: int = 10):
    return {"results": search_service.search(query, max_results)}


@router.post("/extract")
async def extract_webpage(request: WebpageRequest):
    return search_service.get_url_content(request.url)
