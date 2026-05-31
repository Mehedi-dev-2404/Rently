from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    AIRROI_API_KEY: str = ""
    SLACK_BOT_TOKEN: str = ""
    SLACK_SIGNING_SECRET: str = ""
    SLACK_WEBHOOK_URL: str = ""
    ANTHROPIC_API_KEY: str = ""
    MOCK_MODE: bool = True

    class Config:
        env_file = ".env"


settings = Settings()
