import os

from pydantic_settings import BaseSettings, SettingsConfigDict


_ENV_PATH = os.path.join(os.path.dirname(__file__), ".env")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=_ENV_PATH, env_file_encoding="utf-8", extra="ignore")

    # Contact email receiver
    contact_receiver_email: str = "superioruserpics@gmail.com"

    # SMTP settings (set these in .env)
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None
    smtp_use_tls: bool = True
    smtp_from_email: str | None = None


settings = Settings()

