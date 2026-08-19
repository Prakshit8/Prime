from collections import defaultdict, deque


class ConversationManager:

    def __init__(
        self,
        max_messages: int = 30,
    ):
        self._conversations = defaultdict(
            lambda: deque(
                maxlen=max_messages
            )
        )

    def add(
        self,
        conversation_id: str,
        role: str,
        content: str,
    ):

        self._conversations[
            conversation_id
        ].append({
            "role": role,
            "content": content,
        })

    def add_user_message(
        self,
        conversation_id: str,
        message: str,
    ):
        self.add(
            conversation_id,
            "user",
            message,
        )

    def add_assistant_message(
        self,
        conversation_id: str,
        message: str,
    ):
        self.add(
            conversation_id,
            "assistant",
            message,
        )

    def get_history(
        self,
        conversation_id: str,
    ):
        return list(
            self._conversations[
                conversation_id
            ]
        )

    def clear(
        self,
        conversation_id: str,
    ):
        self._conversations.pop(
            conversation_id,
            None,
        )


conversation_manager = ConversationManager()