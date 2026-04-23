from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Database
    postgres_user: str = "webhook"
    postgres_password: str = "webhook"
    postgres_db: str = "webhook_service"
    postgres_host: str = "localhost"
    postgres_port: int = 5432

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    debug: bool = False

    # Delivery behaviour
    max_retry_attempts: int = 5
    retry_backoff_base: int = 2      # seconds; delay = base ^ attempt
    delivery_timeout_seconds: int = 10

    @property
    def database_url(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


# Single import used everywhere: from app.config import settings
settings = Settings()
