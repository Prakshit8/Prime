import json
import re
from datetime import datetime, timedelta
from typing import Any

from pydantic import BaseModel, Field

from app.llm.groq_client import llm_service


class UserIntent(BaseModel):

    intent: str

    goal: str

    entities: dict[str, Any] = Field(
        default_factory=dict
    )

    context: str = ""

    requires_external_action: bool = False

    missing_information: list[str] = Field(
        default_factory=list
    )


class IntentAgent:

    def __init__(self):
        self.llm = llm_service

    @staticmethod
    def _clean_json(response: str) -> str:

        response = response.strip()

        response = re.sub(
            r"^```(?:json)?\s*",
            "",
            response,
            flags=re.IGNORECASE,
        )

        response = re.sub(
            r"\s*```$",
            "",
            response,
        )

        return response.strip()

    def understand(
        self,
        user_message: str,
        conversation_history: list[dict[str, Any]] | None = None,
    ) -> UserIntent:

        history = conversation_history or []
        fallback = self._rule_based_intent(user_message, history)

        if not self.llm.is_configured():
            return fallback

        system_prompt = """
You are PRIME's intent engine.

PRIME is a Jarvis-style personal AI assistant.

Understand the user's request and return ONLY JSON.

Valid intent categories:

conversation
gmail_search
gmail_important
email_draft
email_send
web_search
webpage_read
whatsapp_send
task_create
task_update
task_complete
task_delete
task_list
reminder_create
reminder_list
memory_save
memory_search
memory_update
memory_delete
system_status
unknown

Extract entities such as:

recipient
email
phone_number
subject
message
query
url
task
task_id
date
time
title
description
priority
memory_key
memory_value

Never invent missing information.

If a required value is missing, put its field name into
missing_information.

External actions include sending messages/emails,
creating/deleting tasks/reminders and modifying memory.

Return:

{
  "intent": "...",
  "goal": "...",
  "entities": {},
  "context": "",
  "requires_external_action": false,
  "missing_information": []
}
"""

        prompt = f"""
Conversation:

{json.dumps(history, ensure_ascii=False)}

User:

{user_message}
"""

        try:
            raw = self.llm.generate(
                prompt=prompt,
                system_prompt=system_prompt,
            )
        except Exception:
            return fallback

        try:
            data = json.loads(
                self._clean_json(raw)
            )

            return UserIntent(**data)

        except Exception:
            return fallback

    def _rule_based_intent(
        self,
        user_message: str,
        conversation_history: list[dict[str, Any]],
    ) -> UserIntent:
        text = user_message.strip()
        lower = text.lower()
        entities: dict[str, Any] = {}
        missing: list[str] = []

        if any(word in lower for word in ["system status", "service status", "health"]):
            return UserIntent(intent="system_status", goal="Check PRIME service status")

        if "whatsapp" in lower or lower.startswith("send "):
            message_match = re.search(r"(?:saying|say|message)\s+['\"]?(.+?)['\"]?$", text, re.I)
            phone_match = re.search(r"(\+?\d[\d\s-]{7,}\d)", text)
            recipient_match = re.search(r"send\s+(.+?)\s+(?:a\s+)?whatsapp", text, re.I)
            if message_match:
                entities["message"] = message_match.group(1).strip()
            if phone_match:
                entities["phone_number"] = phone_match.group(1).strip()
            elif recipient_match:
                entities["recipient"] = recipient_match.group(1).strip()
                missing.append("phone_number")
            else:
                missing.append("phone_number")
            if "message" not in entities:
                missing.append("message")
            return UserIntent(
                intent="whatsapp_send",
                goal="Send a WhatsApp message",
                entities=entities,
                requires_external_action=True,
                missing_information=missing,
            )

        if "gmail" in lower or "email" in lower:
            if "important" in lower or "priority" in lower:
                return UserIntent(intent="gmail_important", goal="Check important Gmail messages")
            entities["query"] = text
            return UserIntent(intent="gmail_search", goal="Search Gmail", entities=entities)

        if lower.startswith(("search ", "look up ", "find ")) or "web" in lower or "latest" in lower:
            query = re.sub(r"^(search|look up|find)\s+(the\s+web\s+for\s+)?", "", text, flags=re.I).strip()
            return UserIntent(intent="web_search", goal=f"Search the web for {query}", entities={"query": query})

        url_match = re.search(r"https?://\S+", text)
        if url_match:
            return UserIntent(intent="webpage_read", goal="Read webpage content", entities={"url": url_match.group(0)})

        if lower.startswith("remember ") or "remember that" in lower:
            value = re.sub(r"^remember\s+(that\s+)?", "", text, flags=re.I).strip()
            key = self._memory_key(value)
            return UserIntent(
                intent="memory_save",
                goal="Save persistent memory",
                entities={"memory_key": key, "memory_value": value, "category": "general"},
                requires_external_action=True,
            )

        if "remember" in lower or "memory" in lower or "prefer" in lower:
            return UserIntent(intent="memory_search", goal="Search persistent memory", entities={"query": text})

        if "task" in lower or lower.startswith(("create a task", "add a task", "complete task")):
            if "complete" in lower:
                task_id = self._first_int(lower)
                if task_id is None:
                    missing.append("task_id")
                return UserIntent(intent="task_complete", goal="Complete a task", entities={"task_id": task_id} if task_id else {}, requires_external_action=True, missing_information=missing)
            if lower.startswith(("list", "show")):
                return UserIntent(intent="task_list", goal="List tasks")
            title = re.sub(r"^(create|add)\s+(a\s+)?task\s+(to\s+)?", "", text, flags=re.I).strip()
            if not title:
                missing.append("title")
            entities = {"title": title, "priority": "medium"}
            if "tomorrow" in lower:
                entities["due_date"] = (datetime.now() + timedelta(days=1)).date().isoformat()
            return UserIntent(intent="task_create", goal="Create a task", entities=entities, requires_external_action=True, missing_information=missing)

        if "reminder" in lower or "remind me" in lower:
            if lower.startswith(("list", "show")):
                return UserIntent(intent="reminder_list", goal="List reminders")
            title = re.sub(r"^remind me\s+(to\s+)?", "", text, flags=re.I).strip()
            date = None
            if "tomorrow" in lower:
                date = (datetime.now() + timedelta(days=1)).date().isoformat()
            if not title:
                missing.append("title")
            if not date:
                missing.append("date")
            return UserIntent(intent="reminder_create", goal="Create a reminder", entities={"title": title, "date": date}, requires_external_action=True, missing_information=missing)

        if conversation_history:
            return UserIntent(intent="conversation", goal="Continue the conversation", context="Uses recent conversation context")
        return UserIntent(intent="conversation", goal="Respond conversationally")

    @staticmethod
    def _first_int(text: str) -> int | None:
        match = re.search(r"\d+", text)
        return int(match.group(0)) if match else None

    @staticmethod
    def _memory_key(value: str) -> str:
        words = re.sub(r"[^a-zA-Z0-9\s]", "", value.lower()).split()
        return "_".join(words[:8]) or "memory"


intent_agent = IntentAgent()
