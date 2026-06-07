"""Config. / 설정."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    provider: str = "openai"
    llm_model: str = "gpt-4o-mini"   # anthropic: claude-haiku-4-5-20251001 · ollama: qwen2.5:7b
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    ollama_base_url: str = "http://localhost:11434/v1"
    slack_webhook_url: str = ""       # optional; empty -> print to console
    db_path: str = "./news.db"
    feeds: str = "https://news.google.com/rss/search?q=AI&hl=en-US"  # comma-separated
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
