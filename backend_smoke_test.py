from fastapi.testclient import TestClient

from app.agents.intent_agent import intent_agent
from app.core.executor import executor_agent
from app.core.planner import planner_agent
from app.main import app
from app.tools.registry import tool_registry


client = TestClient(app)
checks = []


def check(name, fn):
    try:
        value = fn()
        checks.append((name, "PASS", value))
    except Exception as exc:
        checks.append((name, "FAIL", repr(exc)))


check("app import/routes", lambda: len(app.routes))
check("GET /health", lambda: client.get("/health").json())
check("GET /docs", lambda: client.get("/docs").status_code)
check("GET /system/status", lambda: client.get("/system/status").json())
check(
    "POST /memory",
    lambda: client.post(
        "/memory",
        json={"key": "preferred_language", "value": "Python", "category": "backend"},
    ).json(),
)
check("GET /memory", lambda: client.get("/memory").json())
check("memory search tool", lambda: tool_registry.execute("memory_search", query="Python"))
check(
    "POST /tasks",
    lambda: client.post(
        "/tasks",
        json={"title": "Finish PRIME backend", "priority": "high"},
    ).json(),
)
check("GET /tasks", lambda: client.get("/tasks").json())
check("complete task", lambda: client.post("/tasks/1/complete").status_code)
check(
    "POST /reminders",
    lambda: client.post(
        "/reminders",
        json={"title": "Review PRIME", "date": "2026-08-20"},
    ).json(),
)
check("GET /reminders", lambda: client.get("/reminders").json())
check("tool registry", lambda: sorted(tool_registry.list_tools().keys()))
check(
    "intent web",
    lambda: intent_agent.understand("Search the web for latest NVIDIA news").model_dump(),
)
check(
    "planner web",
    lambda: planner_agent.create_plan(
        intent_agent.understand("Search the web for latest NVIDIA news")
    ).model_dump(),
)
check(
    "executor status",
    lambda: executor_agent.execute(planner_agent.create_plan(intent_agent.understand("system status"))),
)
check(
    "chat memory confirmation",
    lambda: client.post(
        "/chat",
        json={
            "message": "Remember that I use Python for backend development",
            "conversation_id": "t1",
        },
    ).json(),
)
check(
    "chat memory search",
    lambda: client.post(
        "/chat",
        json={
            "message": "What do you remember about my backend preferences?",
            "conversation_id": "t1",
        },
    ).json(),
)
check(
    "chat whatsapp missing phone",
    lambda: client.post(
        "/chat",
        json={
            "message": "Send Rahul a WhatsApp saying I'll call him later.",
            "conversation_id": "t2",
        },
    ).json(),
)
check("gmail status", lambda: client.get("/gmail/status").json())
check("whatsapp status", lambda: client.get("/whatsapp/status").json())


for name, status, value in checks:
    print(f"{status}: {name}: {value}")

failed = [check for check in checks if check[1] == "FAIL"]
raise SystemExit(1 if failed else 0)
