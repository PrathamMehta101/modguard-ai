from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_ENV = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    app_name: str = "ModGuard AI"
    app_env: str = "development"
    cors_origins: str = "http://localhost:5173"
    database_url: str = ""
    groq_api_key: str = ""
    groq_model: str = "llama-3.1-8b-instant"
    youtube_api_key: str = ""
    youtube_channel_handle: str = "@sundaskhalid"
    ml_allow_max_score: float = 0.35
    ml_review_min_score: float = 0.80

    model_config = SettingsConfigDict(
        env_file=(".env", str(ROOT_ENV)),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
