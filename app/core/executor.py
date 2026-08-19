"""
PRIME Executor.

Responsible for executing an already-approved execution plan.

The executor:
- never decides user intent
- never creates plans
- never asks for confirmation
- validates registered tools
- executes steps sequentially
- stops when a dependent step fails
"""

from typing import Any

from app.core.planner import ExecutionPlan
from app.tools.registry import tool_registry


class ExecutorAgent:

    def __init__(self):
        self.tools = tool_registry

    # =========================================================
    # EXECUTE PLAN
    # =========================================================

    def execute(
        self,
        plan: ExecutionPlan,
    ) -> dict[str, Any]:

        # -----------------------------------------------------
        # Validate plan
        # -----------------------------------------------------

        if plan is None:

            return {
                "status": "error",
                "message": "Execution plan is missing.",
                "results": [],
            }

        # -----------------------------------------------------
        # Missing information
        # -----------------------------------------------------

        if plan.missing_information:

            return {
                "status": "missing_information",
                "message": (
                    "Prime needs more information "
                    "before executing this request."
                ),
                "missing_information": (
                    plan.missing_information
                ),
                "results": [],
            }

        # -----------------------------------------------------
        # Safety gate
        # -----------------------------------------------------

        if plan.requires_confirmation:

            return {
                "status": "confirmation_required",
                "message": (
                    "This action requires user confirmation."
                ),
                "reason": (
                    plan.confirmation_reason
                    or
                    "The requested action can make "
                    "an external change."
                ),
                "results": [],
            }

        # -----------------------------------------------------
        # Empty plan
        # -----------------------------------------------------

        if not plan.steps:

            return {
                "status": "completed",
                "message": "There are no actions to execute.",
                "results": [],
            }

        results: list[dict[str, Any]] = []

        # =====================================================
        # EXECUTE STEPS
        # =====================================================

        for index, step in enumerate(
            plan.steps,
            start=1,
        ):

            # -------------------------------------------------
            # Find tool
            # -------------------------------------------------

            tool = self.tools.get(
                step.tool
            )

            if tool is None:

                results.append({
                    "step": index,
                    "tool": step.tool,
                    "action": step.action,
                    "status": "error",
                    "message": (
                        f"Tool '{step.tool}' "
                        "is not registered."
                    ),
                })

                # A later step may depend on this tool.
                break

            # -------------------------------------------------
            # Get executable function
            # -------------------------------------------------

            function = tool.get(
                "function"
            )

            if not callable(function):

                results.append({
                    "step": index,
                    "tool": step.tool,
                    "action": step.action,
                    "status": "error",
                    "message": (
                        f"Tool '{step.tool}' "
                        "does not have a valid executable function."
                    ),
                })

                break

            # -------------------------------------------------
            # Execute
            # -------------------------------------------------

            try:

                parameters = (
                    step.parameters
                    or {}
                )

                result = function(
                    **parameters
                )

                results.append({
                    "step": index,
                    "tool": step.tool,
                    "action": step.action,
                    "status": "success",
                    "result": result,
                })

            except Exception as error:

                results.append({
                    "step": index,
                    "tool": step.tool,
                    "action": step.action,
                    "status": "error",
                    "message": str(error),
                })

                # -------------------------------------------------
                # Stop execution after failure.
                #
                # This prevents later steps from executing when
                # they may depend on the failed step.
                # -------------------------------------------------

                break

        # =====================================================
        # FINAL STATUS
        # =====================================================

        failed = any(
            item.get("status") == "error"
            for item in results
        )

        successful = sum(
            item.get("status") == "success"
            for item in results
        )

        if failed:

            return {
                "status": "failed",
                "message": (
                    f"Execution stopped after "
                    f"{successful} successful step(s)."
                ),
                "results": results,
            }

        return {
            "status": "completed",
            "message": (
                f"Successfully completed "
                f"{successful} step(s)."
            ),
            "results": results,
        }


# =============================================================
# SINGLETON
# =============================================================

executor_agent = ExecutorAgent()