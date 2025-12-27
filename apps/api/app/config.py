from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "FlowDesk AI"
    ENV: str = "dev"

    DATABASE_URL: str
    REDIS_URL: str

    JWT_SECRET: str
    JWT_EXPIRES_MINUTES: int = 480

    SEED_ADMIN_EMAIL: str = "admin@flowdesk.local"
    SEED_ADMIN_PASSWORD: str = "admin123"

    AI_PROVIDER: str = "stub"  # stub | openai
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"

settings = Settings()
