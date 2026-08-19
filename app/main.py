from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.tools.registry_setup import register_tools

from app.api.routes.chat import router as chat_router
from app.api.routes.gmail import router as gmail_router
from app.api.routes.health import router as health_router
from app.api.routes.memory import router as memory_router
from app.api.routes.reminders import router as reminders_router
from app.api.routes.system import router as system_router
from app.api.routes.tasks import router as tasks_router
from app.api.routes.web import router as web_router
from app.api.routes.whatsapp import router as whatsapp_router


register_tools()


app = FastAPI(
    title="PRIME AI Assistant",
    description=(
        "Jarvis-style personal AI assistant "
        "with real tool execution."
    ),
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(
    health_router
)

app.include_router(
    chat_router
)
app.include_router(system_router)
app.include_router(memory_router)
app.include_router(tasks_router)
app.include_router(reminders_router)
app.include_router(whatsapp_router)
app.include_router(gmail_router)
app.include_router(web_router)


@app.get("/")
def root():

    return {
        "name": "PRIME",
        "status": "online",
        "version": "1.0.0",
    }
