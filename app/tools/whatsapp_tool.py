from app.services.whatsapp_service import whatsapp_service


class WhatsAppTool:

    name = "whatsapp"

    description = (
        "Send WhatsApp messages through "
        "the official Meta WhatsApp Cloud API."
    )

    def send_message(
        self,
        phone_number: str,
        message: str,
    ):
        return whatsapp_service.send_message(
            phone_number,
            message,
        )


whatsapp_tool = WhatsAppTool()