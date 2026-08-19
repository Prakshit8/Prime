from fastapi import APIRouter
from pydantic import BaseModel

from app.services.whatsapp_service import whatsapp_service

router = APIRouter(prefix="/whatsapp", tags=["WhatsApp"])


class WhatsAppSendRequest(BaseModel):
    phone_number: str
    message: str


@router.get("/status")
async def whatsapp_status():
    return whatsapp_service.status()


@router.post("/send")
async def send_whatsapp(request: WhatsAppSendRequest):
    return whatsapp_service.send_message(request.phone_number, request.message)
