from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str

    # Azure Blob Storage
    AZURE_STORAGE_CONNECTION_STRING: str
    AZURE_STORAGE_CONTAINER: str

    # SMTP for Notifications
    SMTP_HOST: str
    SMTP_PORT: int
    SMTP_USER: str
    SMTP_PASSWORD: str
    NOTIFICATION_RECIPIENTS: str  # Comma-separated list

    # AI Backend
    AI_BACKEND_URL: str

    # Monitoring
    CBN_LISTING_URL: str = "https://www.cbn.gov.ng/"
    MONITOR_INTERVAL_MINUTES: int = 30
    SLA_HOURS: int = 24

    # Authentication
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    @property
    def notification_recipients_list(self) -> List[str]:
        return [email.strip() for email in self.NOTIFICATION_RECIPIENTS.split(",") if email.strip()]

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
