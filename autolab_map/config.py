from pydantic_settings import BaseSettings
from pydantic import HttpUrl

class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://autolab:autolab@localhost:5432/autolab"
    bing_api_key: str | None = None
    serpapi_key: str | None = None
    user_agent: str = "autolab-map/0.1"
    class Config:
        env_file = ".env"

settings = Settings()