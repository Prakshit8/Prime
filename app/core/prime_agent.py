from typing import Any

from app.agents.intent_agent import intent_agent
from app.core.confirmation_manager import confirmation_manager
from app.core.conversation_manager import conversation_manager
from app.core.executor import executor_agent
from app.core.planner import ExecutionPlan, planner_agent
from app.llm.groq_client import llm_service
from app.services.response import response_service


class PrimeAgent:

    def __init__(self):
        self.name = "PRIME"

    def run(
        self,
        user_input: str,
        conversation_id: str = "default",
    ) -> dict[str, Any]:

        if not user_input.strip():
            return {
                "status": "error",
                "message": "Message cannot be empty.",
            }

        conversation_manager.add_user_message(
            conversation_id,
            user_input,
        )

        try:

            history = conversation_manager.get_history(
                conversation_id
            )

            intent = intent_agent.understand(
                user_input,
                history,
            )

            if intent.missing_information:

                message = (
                    "I need "
                    + ", ".join(
                        intent.missing_information
                    )
                    + " before I can do that."
                )

                return {
                    "status":
                        "missing_information",
                    "message": message,
                    "missing_information":
                        intent.missing_information,
                    "intent":
                        intent.model_dump(),
                }

            if intent.intent == "conversation":
                if llm_service.is_configured():
                    answer = llm_service.generate(
                        prompt=user_input,
                        system_prompt=(
                            "You are PRIME, a natural personal assistant. "
                            "Be concise, useful and conversational. "
                            "Never claim to have performed an action unless a real tool executed it."
                        ),
                    )
                else:
                    answer = (
                        "Prime's language model is currently unavailable. "
                        "I can still use configured tools such as memory, tasks, reminders, search, and status."
                    )

                conversation_manager.add_assistant_message(
                    conversation_id,
                    answer,
                )

                return {
                    "status": "completed",
                    "message": answer,
                    "intent":
                        intent.model_dump(),
                }

            plan = planner_agent.create_plan(
                intent
            )

            if not plan.steps:

                return {
                    "status": "unsupported",
                    "message":
                        "I understand the request, but I "
                        "don't currently have the required capability.",
                    "intent":
                        intent.model_dump(),
                    "plan":
                        plan.model_dump(),
                }

            if plan.requires_confirmation:

                token = confirmation_manager.create({
                    "plan":
                        plan.model_dump(),
                })

                message = (
                    plan.confirmation_reason
                    + " Do you want me to continue?"
                )

                conversation_manager.add_assistant_message(
                    conversation_id,
                    message,
                )

                return {
                    "status":
                        "confirmation_required",
                    "message": message,
                    "requires_confirmation": True,
                    "confirmation_reason": plan.confirmation_reason,
                    "confirmation_token": token,
                    "intent":
                        intent.model_dump(),
                    "plan":
                        plan.model_dump(),
                }

            execution = executor_agent.execute(
                plan
            )

            response = response_service.build_response(
                execution
            )

            conversation_manager.add_assistant_message(
                conversation_id,
                response["message"],
            )

            return {
                **response,
                "intent":
                    intent.model_dump(),
                "plan":
                    plan.model_dump(),
                "execution":
                    execution,
            }

        except Exception:

            return {
                "status": "error",
                "message": "Prime could not complete the request.",
                "requires_confirmation": False,
                "results": [],
            }

    def confirm(
        self,
        token: str,
        conversation_id: str = "default",
    ):

        pending = confirmation_manager.consume(
            token
        )

        if not pending:
            return {
                "status": "error",
                "message":
                    "Confirmation expired or is invalid.",
            }

        try:

            plan = ExecutionPlan(
                **pending["action"]["plan"]
            )

            plan.requires_confirmation = False

            execution = executor_agent.execute(
                plan
            )

            response = response_service.build_response(
                execution
            )

            conversation_manager.add_assistant_message(
                conversation_id,
                response["message"],
            )

            return {
                **response,
                "execution": execution,
                "plan": plan.model_dump(),
            }

        except Exception:

            return {
                "status": "error",
                "message": "Prime could not complete the confirmed action.",
            }


prime_agent = PrimeAgent()
