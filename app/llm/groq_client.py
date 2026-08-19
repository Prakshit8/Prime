import logging

from groq import Groq

from app.core.config import settings


logger = logging.getLogger(__name__)


class GroqClient:

    def __init__(self):
        self.client = None
        self.model = settings.MODEL_NAME
        self.last_error: str | None = None
        if settings.GROQ_API_KEY:
            self.client = Groq(api_key=settings.GROQ_API_KEY)

    def is_configured(self) -> bool:
        return self.client is not None

    def generate(
        self,
        prompt: str,
        system_prompt: str,
    ) -> str:

        if not prompt or not prompt.strip():
            raise ValueError(
                "Prompt cannot be empty."
            )

        if self.client is None:
            raise RuntimeError(
                "Prime's language model is currently unavailable. Configure GROQ_API_KEY."
            )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt,
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    },
                ],
                temperature=0.2,
            )

            if not response.choices:
                raise RuntimeError(
                    "Groq returned no choices."
                )

            content = response.choices[0].message.content

            if not content:
                raise RuntimeError(
                    "Groq returned an empty response."
                )

            return content.strip()

        except Exception as error:
            self.last_error = "LLM request failed."
            if error.__class__.__name__ == "AuthenticationError":
                self.client = None
                self.last_error = "Groq authentication failed. Check GROQ_API_KEY."
            logger.warning("Groq request failed: %s", self.last_error)
            raise RuntimeError(
                self.last_error
            ) from error


llm_service = GroqClient()
