from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    database_url: str
    redis_url: str
    sonarqube_url: str
    sonarqube_token: str
    github_token: str
    github_webhook_secret: str
    jenkins_url: str
    jenkins_user: str
    jenkins_token: str
    slack_webhook_url: str
    slack_bot_token: str
    confluence_url: str
    confluence_user: str
    confluence_apitoken: str
    min_quality_score: int = 80
    min_test_coverage: int = 80
    max_complexity: int = 15
    max_duplication: int = 3
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    workers: int = 4

    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache
def get_settings():
    return Settings()
