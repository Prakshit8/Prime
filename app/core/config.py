from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]
APP_DIR = BASE_DIR / "app"


class Settings(BaseSettings):

    APP_NAME: str = "PRIME"
    ENVIRONMENT: str = "development"

    GROQ_API_KEY: str | None = None
    MODEL_NAME: str = "llama-3.3-70b-versatile"

    SEARCH_PROVIDER: str = "duckduckgo"
    GOOGLE_SEARCH_API_KEY: str | None = None
    GOOGLE_SEARCH_CX: str | None = None
    BING_SEARCH_API_KEY: str | None = None

    GOOGLE_CLIENT_ID: str | None = None
    GOOGLE_CLIENT_SECRET: str | None = None
    GOOGLE_CREDENTIALS_FILE: str = str(APP_DIR / "credentials.json")
    GOOGLE_TOKEN_FILE: str = str(APP_DIR / "token.json")

    WHATSAPP_ACCESS_TOKEN: str | None = None
    WHATSAPP_PHONE_NUMBER_ID: str | None = None
    WHATSAPP_VERIFY_TOKEN: str | None = None
    WHATSAPP_API_VERSION: str = "v23.0"

    FRONTEND_URL: str = "http://localhost:5173"

    DATA_DIR: str = str(BASE_DIR / "data")

    model_config = SettingsConfigDict(
        env_file=(".env", str(APP_DIR / ".env")),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def llm_configured(self) -> bool:
        return bool(self.GROQ_API_KEY)

    @property
    def whatsapp_configured(self) -> bool:
        return bool(self.WHATSAPP_ACCESS_TOKEN and self.WHATSAPP_PHONE_NUMBER_ID)

    @property
    def gmail_configured(self) -> bool:
        return Path(self.GOOGLE_CREDENTIALS_FILE).exists() or bool(
            self.GOOGLE_CLIENT_ID and self.GOOGLE_CLIENT_SECRET
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
