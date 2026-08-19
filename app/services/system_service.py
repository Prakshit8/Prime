from app.core.config import settings
from app.llm.groq_client import llm_service
from app.services.gmail_service import gmail_service
from app.services.memory_service import memory_service
from app.services.reminder_service import reminder_service
from app.services.search_service import search_service
from app.services.task_service import task_service
from app.services.whatsapp_service import whatsapp_service


class SystemService:
    def get_health(self):
        return {"status": "ok", "service": settings.APP_NAME}

    def get_status(self):
        return {
            "prime": {"connected": True, "detail": "Running"},
            "llm": {
                "connected": llm_service.is_configured(),
                "detail": (
                    "Configured"
                    if llm_service.is_configured()
                    else (llm_service.last_error or "GROQ_API_KEY is not configured.")
                ),
                "model": settings.MODEL_NAME,
            },
            "gmail": gmail_service.status(),
            "whatsapp": whatsapp_service.status(),
            "web_search": {"connected": True, "detail": "DuckDuckGo/DDGS available at runtime."},
            "memory": {"connected": True, "detail": f"{len(memory_service.list_memories())} memories stored."},
            "tasks": {"connected": True, "detail": f"{len(task_service.get_tasks())} tasks stored."},
            "reminders": {"connected": True, "detail": f"{len(reminder_service.get_reminders())} reminders stored."},
        }


system_service = SystemService()
