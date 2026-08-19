from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.memory_service import memory_service

router = APIRouter(prefix="/memory", tags=["Memory"])


class MemoryRequest(BaseModel):
    key: str
    value: str
    category: str = "general"


class MemoryUpdateRequest(BaseModel):
    value: str | None = None
    category: str | None = None


@router.get("")
async def list_memory(category: str | None = None):
    return {"memory": memory_service.list_memories(category)}


@router.post("")
async def save_memory(request: MemoryRequest):
    return memory_service.save_memory(request.key, request.value, request.category)


@router.get("/{key}")
async def get_memory(key: str):
    memory = memory_service.get_memory(key)
    if not memory:
        raise HTTPException(status_code=404, detail="Memory not found.")
    return memory


@router.patch("/{key}")
async def update_memory(key: str, request: MemoryUpdateRequest):
    memory = memory_service.update_memory(key, request.model_dump())
    if not memory:
        raise HTTPException(status_code=404, detail="Memory not found.")
    return memory


@router.delete("/{key}")
async def delete_memory(key: str):
    memory = memory_service.delete_memory(key)
    if not memory:
        raise HTTPException(status_code=404, detail="Memory not found.")
    return {"deleted": memory}
