from fastapi import APIRouter
from pydantic import BaseModel

from app.services.reminder_service import reminder_service

router = APIRouter(prefix="/reminders", tags=["Reminders"])


class ReminderRequest(BaseModel):
    title: str
    date: str
    time: str | None = None
    category: str = "general"
    source: str = "manual"
    description: str = ""
    email_id: str | None = None


@router.get("")
async def list_reminders():
    return {"reminders": reminder_service.get_reminders()}


@router.post("")
async def create_reminder(request: ReminderRequest):
    return reminder_service.create_reminder(**request.model_dump())
