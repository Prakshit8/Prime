"""
Chat API for PRIME.

This is the primary entry point for conversational interaction
with the Prime agent.
"""

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.agent_service import agent_service


router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


class ChatRequest(BaseModel):

    message: str = Field(
        ...,
        min_length=1,
        description="Message sent to Prime",
    )

    conversation_id: str | None = Field(
        default=None,
        description="Conversation identifier",
    )


class ChatResponse(BaseModel):

    status: str

    message: str

    requires_confirmation: bool = False

    confirmation_reason: str = ""

    results: list[dict[str, Any]] = Field(
        default_factory=list
    )

    confirmation_token: str | None = None
    missing_information: list[str] = Field(default_factory=list)
    intent: dict[str, Any] | None = None
    plan: dict[str, Any] | None = None
    execution: dict[str, Any] | None = None


class ConfirmRequest(BaseModel):
    token: str = Field(..., min_length=1)
    conversation_id: str | None = None


@router.post(
    "",
    response_model=ChatResponse,
)
def chat(request: ChatRequest):

    try:

        result = agent_service.process_message(
            message=request.message,
            conversation_id=request.conversation_id or "default",
        )

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Prime failed to process the request.",
        )


@router.post("/confirm")
def confirm(request: ConfirmRequest):
    return agent_service.confirm(
        token=request.token,
        conversation_id=request.conversation_id or "default",
    )
