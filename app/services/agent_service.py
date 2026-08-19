from app.core.prime_agent import prime_agent


class AgentService:

    def process_message(
        self,
        message: str,
        conversation_id: str = "default",
    ):

        if not message.strip():
            raise ValueError(
                "Message cannot be empty."
            )

        return prime_agent.run(
            message.strip(),
            conversation_id,
        )

    def confirm(
        self,
        token: str,
        conversation_id: str = "default",
    ):

        return prime_agent.confirm(
            token,
            conversation_id,
        )


agent_service = AgentService()