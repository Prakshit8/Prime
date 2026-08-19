from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.task_service import task_service

router = APIRouter(prefix="/tasks", tags=["Tasks"])


class TaskRequest(BaseModel):
    title: str
    description: str = ""
    priority: str = "medium"
    category: str = "general"
    due_date: str | None = None
    due_time: str | None = None


class TaskUpdateRequest(BaseModel):
    title: str | None = None
    description: str | None = None
    priority: str | None = None
    category: str | None = None
    due_date: str | None = None
    due_time: str | None = None


@router.get("")
async def list_tasks(status: str | None = None, priority: str | None = None):
    return {"tasks": task_service.get_tasks(status, priority)}


@router.post("")
async def create_task(request: TaskRequest):
    return task_service.create_task(**request.model_dump())


@router.patch("/{task_id}")
async def update_task(task_id: int, request: TaskUpdateRequest):
    task = task_service.update_task(task_id, request.model_dump())
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    return task


@router.post("/{task_id}/complete")
async def complete_task(task_id: int):
    task = task_service.complete_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    return task


@router.delete("/{task_id}")
async def delete_task(task_id: int):
    task = task_service.delete_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    return {"deleted": task}
