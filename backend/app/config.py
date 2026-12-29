from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str = model_config.get("DATABASE_URL")
    redis_url: str = model_config.get("REDIS_URL")

    # Fast = 1s, 2s, 4s, 8s, ...
    # Normal = 1m, 2m, 4m, 10m, 30m, 1h, 2h, ...
    retry_schedule_mode: str = "normal"
    queue_key: str = "eventflow:deliveries"

    default_max_attempts: int = 8
    http_timeout_seconds: float = 10.0



@lru_cache
def get_settings() -> Settings:
    return Settings()
