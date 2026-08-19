from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from app.core.config import settings


CREDENTIALS_FILE = Path(settings.GOOGLE_CREDENTIALS_FILE)
TOKEN_FILE = Path(settings.GOOGLE_TOKEN_FILE)


GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.compose",
]


def get_gmail_credentials() -> Credentials:

    credentials = None

    # ---------------------------------------------------------
    # Load existing token
    # ---------------------------------------------------------

    if TOKEN_FILE.exists():

        credentials = Credentials.from_authorized_user_file(
            str(TOKEN_FILE),
            GMAIL_SCOPES,
        )

    # ---------------------------------------------------------
    # Refresh expired credentials
    # ---------------------------------------------------------

    if (
        credentials
        and credentials.expired
        and credentials.refresh_token
    ):

        credentials.refresh(Request())

        save_credentials(credentials)

        return credentials

    # ---------------------------------------------------------
    # Existing valid credentials
    # ---------------------------------------------------------

    if credentials and credentials.valid:

        return credentials

    # ---------------------------------------------------------
    # First-time OAuth authentication
    # ---------------------------------------------------------

    if not CREDENTIALS_FILE.exists():

        raise RuntimeError(
            "Gmail is not configured. Please complete Google OAuth setup."
        )

    flow = InstalledAppFlow.from_client_secrets_file(
        str(CREDENTIALS_FILE),
        GMAIL_SCOPES,
    )

    credentials = flow.run_local_server(
        port=0,
        access_type="offline",
        prompt="consent",
    )

    save_credentials(credentials)

    return credentials


def save_credentials(credentials: Credentials) -> None:

    TOKEN_FILE.write_text(
        credentials.to_json(),
        encoding="utf-8",
    )
