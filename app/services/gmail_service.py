import base64
from email.mime.text import MIMEText

from googleapiclient.discovery import build

from app.services.gmail_auth import get_gmail_credentials


class GmailService:

    def __init__(self):
        self.service = None

    def _get_service(self):

        if self.service is None:

            credentials = get_gmail_credentials()

            self.service = build(
                "gmail",
                "v1",
                credentials=credentials,
            )

        return self.service

    def status(self):
        if not get_gmail_configured():
            return {
                "connected": False,
                "detail": "Gmail is not configured. Please complete Google OAuth setup.",
            }
        return {
            "connected": True,
            "detail": "OAuth credentials are available.",
        }

    def search(
        self,
        query="",
        max_results=20,
    ):

        service = self._get_service()

        response = (
            service.users()
            .messages()
            .list(
                userId="me",
                q=query,
                maxResults=max_results,
            )
            .execute()
        )

        results = []

        for message in response.get(
            "messages",
            [],
        ):

            email = (
                service.users()
                .messages()
                .get(
                    userId="me",
                    id=message["id"],
                    format="metadata",
                    metadataHeaders=[
                        "From",
                        "To",
                        "Subject",
                        "Date",
                    ],
                )
                .execute()
            )

            headers = {
                h["name"]: h["value"]
                for h in email.get(
                    "payload",
                    {}
                ).get(
                    "headers",
                    []
                )
            }

            results.append({
                "id": email["id"],
                "thread_id":
                    email.get("threadId"),
                "from":
                    headers.get("From", ""),
                "to":
                    headers.get("To", ""),
                "subject":
                    headers.get("Subject", ""),
                "date":
                    headers.get("Date", ""),
                "snippet":
                    email.get("snippet", ""),
            })

        return results

    def draft(
        self,
        recipient,
        subject,
        body,
    ):

        service = self._get_service()

        message = MIMEText(
            body,
            "plain",
            "utf-8",
        )

        message["to"] = recipient
        message["subject"] = subject

        raw = base64.urlsafe_b64encode(
            message.as_bytes()
        ).decode()

        draft = (
            service.users()
            .drafts()
            .create(
                userId="me",
                body={
                    "message": {
                        "raw": raw
                    }
                },
            )
            .execute()
        )

        return {
            "status": "drafted",
            "draft_id": draft["id"],
        }

    def send(
        self,
        recipient,
        subject,
        body,
    ):

        service = self._get_service()

        message = MIMEText(
            body,
            "plain",
            "utf-8",
        )

        message["to"] = recipient
        message["subject"] = subject

        raw = base64.urlsafe_b64encode(
            message.as_bytes()
        ).decode()

        sent = (
            service.users()
            .messages()
            .send(
                userId="me",
                body={"raw": raw},
            )
            .execute()
        )

        return {
            "status": "sent",
            "message_id": sent["id"],
        }


gmail_service = GmailService()


def get_gmail_configured() -> bool:
    from app.core.config import settings

    return settings.gmail_configured
