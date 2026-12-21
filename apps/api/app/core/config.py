from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    app_name: str = "NEXORA AI"
    api_prefix: str = "/api/v1"
    log_level: str = "INFO"
    allowed_origins: str = "http://localhost:5173"

    database_url: str = "sqlite:///./nexora_dev.db"
    auth_provider: str = "local"
    jwt_secret_key: str = "dev-only-change-me-in-production-32bytes"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    llm_provider: str = "mock"
    gemini_api_key: str = ""
    openai_api_key: str = ""
    embedding_provider: str = "local_hash"
    embedding_dim: int = 384

    max_upload_size_mb: int = 20
    upload_storage_dir: str = "./local_storage"
    rate_limit_requests_per_minute: int = 60

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024


settings = Settings()

if settings.app_env.lower() == "production":
    if settings.database_url.startswith("sqlite"):
        raise ValueError("Production requires a PostgreSQL DATABASE_URL; SQLite fallback is blocked.")
    if settings.jwt_secret_key == "dev-only-change-me-in-production-32bytes" or len(settings.jwt_secret_key) < 32:
        raise ValueError("Production requires a secure JWT_SECRET_KEY of at least 32 characters.")
