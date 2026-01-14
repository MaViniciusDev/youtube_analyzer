import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import PostgresDsn, RedisDsn

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Database
    # Using str because Pydantic V2 PostgresDsn is strict about schemes
    # and we need 'postgresql+psycopg://'
    DATABASE_URL: str

    # Redis (Celery)
    REDIS_URL: RedisDsn

    # Security
    TOKEN_ENCRYPTION_KEY: str  # Fernet key (32 url-safe base64-encoded bytes)

    # Google OAuth Paths
    GOOGLE_WRITER_CLIENT_SECRET_PATH: str = "google_oauth/writer_client_secret.json"
    GOOGLE_CHANNEL_CLIENT_SECRET_PATH: str = "google_oauth/channel_client_secret.json"

    # App Config
    APP_NAME: str = "Youtube Analyzer"

settings = Settings()
