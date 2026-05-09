from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://chatbot:chatbot@localhost:5432/chatbot"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-haiku-4-5-20251001"
    max_doc_chars: int = 500_000
    history_turns: int = 20

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)


settings = Settings()
