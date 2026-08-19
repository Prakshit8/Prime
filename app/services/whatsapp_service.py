import requests

from app.core.config import settings


class WhatsAppService:

    def __init__(self):

        self.access_token = (
            settings.WHATSAPP_ACCESS_TOKEN
        )

        self.phone_number_id = (
            settings.WHATSAPP_PHONE_NUMBER_ID
        )

        self.api_version = (
            settings.WHATSAPP_API_VERSION
        )

    def _validate(self):

        if not self.is_configured():
            raise RuntimeError(
                "WhatsApp is not configured."
            )

    def is_configured(self) -> bool:
        return bool(self.access_token and self.phone_number_id)

    def status(self):
        if self.is_configured():
            return {"connected": True, "detail": "Configured"}
        return {"connected": False, "detail": "WhatsApp is not configured."}

    def send_message(
        self,
        phone_number: str,
        message: str,
    ):

        self._validate()

        phone_number = (
            phone_number
            .replace("+", "")
            .replace(" ", "")
            .replace("-", "")
        )

        url = (
            f"https://graph.facebook.com/"
            f"{self.api_version}/"
            f"{self.phone_number_id}/messages"
        )

        headers = {
            "Authorization":
                f"Bearer {self.access_token}",
            "Content-Type":
                "application/json",
        }

        payload = {
            "messaging_product": "whatsapp",
            "to": phone_number,
            "type": "text",
            "text": {
                "body": message,
            },
        }

        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=20,
        )

        if not response.ok:
            raise RuntimeError(
                f"WhatsApp API error "
                f"{response.status_code}: "
                "request was rejected by Meta."
            )

        data = response.json()

        return {
            "status": "sent",
            "phone_number": phone_number,
            "message": message,
            "response": data,
        }


whatsapp_service = WhatsAppService()
