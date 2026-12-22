from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки приложения (аналог application.properties).

    Значения берутся из переменных окружения или файла .env.
    """

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    app_name: str = "library-management"
    server_host: str = "127.0.0.1"
    server_port: int = 8080

    database_url: str = (
        "postgresql+psycopg://postgres:postgres@localhost:5432/library_db"
    )
    show_sql: bool = False
    load_test_data: bool = True

    session_cookie: str = "SESSIONID"
    session_lifetime_minutes: int = 30


@lru_cache
def get_settings() -> Settings:
    return Settings()
