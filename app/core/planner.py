"""
PRIME Planner.

Converts a structured UserIntent into a safe,
executable ExecutionPlan.

The planner NEVER executes tools.
"""

import json
import re
from typing import Any

from pydantic import BaseModel, Field

from app.agents.intent_agent import UserIntent
from app.llm.groq_client import llm_service
from app.tools.registry import tool_registry


# ============================================================
# PLAN MODELS
# ============================================================


class PlanStep(BaseModel):
    tool: str
    action: str
    parameters: dict[str, Any] = Field(
        default_factory=dict
    )
    reason: str = ""


class ExecutionPlan(BaseModel):
    intent: str
    goal: str

    steps: list[PlanStep] = Field(
        default_factory=list
    )

    requires_confirmation: bool = False

    confirmation_reason: str = ""

    missing_information: list[str] = Field(
        default_factory=list
    )


# ============================================================
# PLANNER
# ============================================================


class PlannerAgent:

    def __init__(self):

        self.llm = llm_service
        self.tools = tool_registry

    # --------------------------------------------------------
    # Clean JSON returned by LLM
    # --------------------------------------------------------

    @staticmethod
    def _clean_json(
        response: str,
    ) -> str:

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

    # --------------------------------------------------------
    # Create execution plan
    # --------------------------------------------------------

    def create_plan(
        self,
        user_intent: UserIntent,
    ) -> ExecutionPlan:

        if user_intent is None:

            raise ValueError(
                "User intent is required."
            )

        available_tools = (
            self.tools.list_tools()
        )

        fallback = self._deterministic_plan(user_intent, available_tools)

        if not self.llm.is_configured():
            return fallback

        system_prompt = f"""
You are PRIME's planning engine.

PRIME is a Jarvis-style personal AI assistant.

Your responsibility is to convert a structured
UserIntent into a safe executable plan.

You NEVER execute tools.

AVAILABLE TOOLS:

{json.dumps(
    available_tools,
    indent=2,
    ensure_ascii=False,
)}

Return ONLY valid JSON.

Required format:

{{
    "intent": "intent category",
    "goal": "what Prime needs to accomplish",
    "steps": [
        {{
            "tool": "exact registered tool name",
            "action": "action being performed",
            "parameters": {{}},
            "reason": "why this step is required"
        }}
    ],
    "requires_confirmation": false,
    "confirmation_reason": "",
    "missing_information": []
}}

RULES:

1. ONLY use tools listed in AVAILABLE TOOLS.

2. NEVER invent a tool.

3. NEVER execute a tool.

4. Use the exact registered tool name.

5. Put ALL function arguments inside parameters.

6. Never fabricate missing information.

7. If critical information is missing,
   put it inside missing_information.

8. If required information is missing,
   steps should normally be empty.

9. Reading/searching information does NOT require confirmation.

10. External side effects REQUIRE confirmation.

Examples of actions requiring confirmation:

- send email
- send WhatsApp message
- create task
- delete task
- create reminder
- delete reminder
- modify persistent memory
- any external automation

11. Searching Gmail does NOT require confirmation.

12. Reading Gmail does NOT require confirmation.

13. Searching the web does NOT require confirmation.

14. Reading reminders does NOT require confirmation.

15. Reading tasks does NOT require confirmation.

16. Reading memory does NOT require confirmation.

17. A multi-step plan is allowed.

18. Never assume recipient, phone number,
    email address, message, date, time,
    or other critical information.

19. Return JSON only.
"""

        prompt = f"""
USER INTENT:

{json.dumps(
    user_intent.model_dump(),
    indent=2,
    ensure_ascii=False,
)}

Create the safest executable plan.
"""

        try:
            raw_response = self.llm.generate(
                prompt=prompt,
                system_prompt=system_prompt,
            )
        except Exception:
            return fallback

        cleaned_response = self._clean_json(
            raw_response
        )

        try:

            data = json.loads(
                cleaned_response
            )

        except json.JSONDecodeError as error:

            return fallback

        try:

            plan = ExecutionPlan(
                **data
            )

        except Exception as error:

            return fallback

        # ----------------------------------------------------
        # Validate tools
        # ----------------------------------------------------

        registered_tools = set(
            available_tools.keys()
        )

        for step in plan.steps:

            if step.tool not in registered_tools:

                raise ValueError(
                    f"Planner generated unregistered "
                    f"tool: {step.tool}"
                )

            tool = self.tools.get(
                step.tool
            )

            if not tool:

                raise ValueError(
                    f"Tool not found: {step.tool}"
                )

            if not callable(
                tool.get("function")
            ):

                raise ValueError(
                    f"Tool '{step.tool}' "
                    "has no executable function."
                )

        # ----------------------------------------------------
        # Automatic safety enforcement
        # ----------------------------------------------------

        dangerous_intents = {
            "email_send",
            "whatsapp_send",
            "task_create",
            "task_update",
            "task_delete",
            "reminder_create",
            "reminder_delete",
            "memory_save",
            "memory_update",
            "memory_delete",
            "automation",
        }

        if (
            user_intent.intent
            in dangerous_intents
            and plan.steps
        ):

            plan.requires_confirmation = True

            if not plan.confirmation_reason:

                plan.confirmation_reason = (
                    "This action will make a real change "
                    "on your behalf. Please confirm before "
                    "I continue."
                )

        # ----------------------------------------------------
        # Missing information always wins
        # ----------------------------------------------------

        if plan.missing_information:

            plan.steps = []

            plan.requires_confirmation = False

            plan.confirmation_reason = ""

        return plan

    def _deterministic_plan(
        self,
        user_intent: UserIntent,
        available_tools: dict[str, Any],
    ) -> ExecutionPlan:
        if user_intent.missing_information:
            return ExecutionPlan(
                intent=user_intent.intent,
                goal=user_intent.goal,
                missing_information=user_intent.missing_information,
            )

        intent_tool = {
            "gmail_search": "gmail_search",
            "gmail_important": "gmail_important",
            "web_search": "web_search",
            "webpage_read": "get_webpage_content",
            "whatsapp_send": "whatsapp_send",
            "task_create": "task_create",
            "task_list": "task_list",
            "task_update": "task_update",
            "task_complete": "task_complete",
            "task_delete": "task_delete",
            "reminder_create": "reminder_create",
            "reminder_list": "reminder_list",
            "memory_save": "memory_save",
            "memory_search": "memory_search",
            "memory_update": "memory_update",
            "memory_delete": "memory_delete",
            "system_status": "system_status",
        }
        tool_name = intent_tool.get(user_intent.intent)
        if not tool_name or tool_name not in available_tools:
            return ExecutionPlan(intent=user_intent.intent, goal=user_intent.goal)

        params = dict(user_intent.entities)
        aliases = {
            "memory_key": "key",
            "memory_value": "value",
        }
        for source, target in aliases.items():
            if source in params:
                params[target] = params.pop(source)

        side_effects = {
            "email_send",
            "whatsapp_send",
            "task_create",
            "task_update",
            "task_delete",
            "task_complete",
            "reminder_create",
            "memory_save",
            "memory_update",
            "memory_delete",
        }

        confirmation_reason = ""
        if user_intent.intent in side_effects:
            confirmation_reason = "This action will make a real change on your behalf."

        return ExecutionPlan(
            intent=user_intent.intent,
            goal=user_intent.goal,
            steps=[
                PlanStep(
                    tool=tool_name,
                    action=user_intent.intent,
                    parameters=params,
                    reason=f"Handle {user_intent.intent}.",
                )
            ],
            requires_confirmation=user_intent.intent in side_effects,
            confirmation_reason=confirmation_reason,
        )


# ============================================================
# SINGLETON
# ============================================================


planner_agent = PlannerAgent()
