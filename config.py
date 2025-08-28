from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/notes_db"
    database_url_test: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/notes_test_db"

    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    app_name: str = "Notes API"
    debug: bool = True

    bcrypt_rounds: int = 12

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
