# PRIME Backend

This project scaffolds the PRIME backend architecture with FastAPI routes, core agent modules, LLM integration, tools, services, and data folders.

## Structure

- app/
  - api/
  - core/
  - llm/
  - tools/
  - services/
  - data/

## Run

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Endpoints

- /chat
- /health
- /tasks
- /reminders
- /memory
- /system
- /whatsapp
