from app.services.gmail_service import gmail_service


class GmailTool:

    name = "gmail"

    description = (
        "Search, read and send Gmail messages."
    )

    def search_emails(
        self,
        query: str = "",
        max_results: int = 20,
    ):
        return gmail_service.search(
            query,
            max_results,
        )

    def get_important_emails(
        self,
        max_results: int = 20,
    ):
        return gmail_service.search(
            "in:inbox newer_than:14d",
            max_results,
        )

    def draft_email(
        self,
        recipient: str,
        subject: str,
        body: str,
    ):
        return gmail_service.draft(
            recipient,
            subject,
            body,
        )

    def send_email(
        self,
        recipient: str,
        subject: str,
        body: str,
    ):
        return gmail_service.send(
            recipient,
            subject,
            body,
        )


gmail_tool = GmailTool()