from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    deepseek_api_key: str
    deepseek_base_url: str = "https://api.deepseek.com/v1"
    deepseek_model: str = "deepseek-chat"

    database_url: str = "postgresql+asyncpg://ppuser:ppdevpass@localhost:5432/printing_press"
    database_url_sync: str = "postgresql+psycopg2://ppuser:ppdevpass@localhost:5432/printing_press"

    redis_url: str = "redis://localhost:6379/0"

    llm_max_tokens: int = 4096
    llm_temperature: float = 0.7

    class Config:
        env_file = ".env"
