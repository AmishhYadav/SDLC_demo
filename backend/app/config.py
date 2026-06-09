"""Configuration for the AI Engineering Pilot Demo backend."""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Azure DevOps
    ado_org: str = ""
    ado_project: str = ""
    ado_pat: str = ""

    # GitHub
    github_token: str = ""
    github_repo: str = ""  # "owner/repo"

    # AI Provider
    ai_provider: str = "mock"  # "mock" | "claude" | "openai" | "gemini"
    ai_model: str = "claude-3-5-sonnet-20240620"
    anthropic_api_key: str = ""
    openai_api_key: str = ""
    gemini_api_key: str = ""

    # App
    mock_mode: bool = True
    database_url: str = "sqlite+aiosqlite:///./sdlc_demo.db"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
