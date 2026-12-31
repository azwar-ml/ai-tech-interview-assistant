from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    PRIMARY_MODEL: str = "openai/gpt-oss-120b"
    BACKUP_MODEL: str = "openai/gpt-oss-20b"
    GEMINI_MODEL: str = "gemini-2.5-flash"
    MAX_COMPLETION_TOKENS: int = 1500
    DATABASE_URL: str = "sqlite:///chat_history.db"
    GROQ_API_KEY: str | None = None
    GEMINI_API_KEY: str | None = None


settings = Settings()
