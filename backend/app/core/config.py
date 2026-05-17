from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Photo Backend"
    api_v1_prefix: str = "/api/v1"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/ai_photo"
    storage_endpoint: str = "http://localhost:9000"
    storage_bucket: str = "images"
    ai_provider: str = "flux-local"
    flux_api_url: str = "http://127.0.0.1:8001"
    flux_request_timeout_seconds: float = 900.0
    max_upload_size_mb: int = 10
    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
