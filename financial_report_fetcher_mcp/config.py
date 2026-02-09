"""
Configuration management for Financial Report Fetcher MCP.
Uses pydantic-settings for type-safe configuration with environment variables.
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Required API Keys
    openai_api_key: str = Field(..., env="OPENAI_API_KEY")
    firecrawl_api_key: str = Field(..., env="FIRECRAWL_API_KEY")
    
    # LLM Configuration
    openai_model: str = Field(default="gpt-4o", env="OPENAI_MODEL")
    
    # Browser-Use Configuration
    browser_use_max_steps: int = Field(default=15, env="BROWSER_USE_MAX_STEPS")
    browser_use_headless: bool = Field(default=True, env="BROWSER_USE_HEADLESS")
    
    # MCP Server Configuration
    mcp_server_host: str = Field(default="localhost", env="MCP_SERVER_HOST")
    mcp_server_port: int = Field(default=8000, env="MCP_SERVER_PORT")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


def get_settings() -> Settings:
    """Get application settings singleton."""
    return Settings()
