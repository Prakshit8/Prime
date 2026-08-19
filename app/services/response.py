from typing import Any


class ResponseService:

    def build_response(
        self,
        result: dict[str, Any],
    ):

        status = result.get(
            "status",
            "unknown",
        )

        if status == "confirmation_required":

            return {
                "status":
                    "confirmation_required",
                "message":
                    result.get(
                        "reason",
                        "Please confirm this action.",
                    ),
                "requires_confirmation": True,
                "confirmation_reason":
                    result.get(
                        "reason",
                        "",
                    ),
                "results": [],
            }

        if status == "missing_information":

            missing = result.get(
                "missing_information",
                [],
            )

            return {
                "status":
                    "missing_information",
                "message":
                    "I need: "
                    + ", ".join(missing),
                "requires_confirmation": False,
                "missing_information": missing,
                "results": [],
            }

        if status in {
            "failed",
            "error",
        }:

            return {
                "status": status,
                "message":
                    result.get(
                        "message",
                        "Prime could not complete the request.",
                    ),
                "requires_confirmation": False,
                "results":
                    result.get(
                        "results",
                        [],
                    ),
            }

        return {
            "status": "completed",
            "message":
                result.get(
                    "message",
                    "Done.",
                ),
            "requires_confirmation": False,
            "results":
                result.get(
                    "results",
                    [],
                ),
        }


response_service = ResponseService()