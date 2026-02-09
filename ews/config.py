"""
Configuration for EWS Event-Driven AI Core
"""
import os
from typing import Optional

class Config:
    """Global configuration"""
    
    # LLM Configuration
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    ANTHROPIC_API_KEY: Optional[str] = os.getenv("ANTHROPIC_API_KEY")
    GEMINI_API_KEY: Optional[str] = os.getenv("GEMINI_API_KEY")
    
    # Default LLM provider: "openai", "anthropic", or "gemini"
    DEFAULT_LLM_PROVIDER: str = os.getenv("DEFAULT_LLM_PROVIDER", "openai")
    
    # Model names
    OPENAI_MODEL: str = "gpt-4-turbo-preview"
    ANTHROPIC_MODEL: str = "claude-3-opus-20240229"
    GEMINI_MODEL: str = "gemini-1.5-pro"
    
    # Agent configuration
    MAX_ITERATIONS: int = 10  # Max ReAct loop iterations
    TIMEOUT_SECONDS: int = 300  # 5 minutes timeout
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    @classmethod
    def get_llm_config(cls):
        """Get LLM configuration"""
        if cls.DEFAULT_LLM_PROVIDER == "openai":
            return {
                "provider": "openai",
                "api_key": cls.OPENAI_API_KEY,
                "model": cls.OPENAI_MODEL
            }
        elif cls.DEFAULT_LLM_PROVIDER == "anthropic":
            return {
                "provider": "anthropic",
                "api_key": cls.ANTHROPIC_API_KEY,
                "model": cls.ANTHROPIC_MODEL
            }
        elif cls.DEFAULT_LLM_PROVIDER == "gemini":
            return {
                "provider": "gemini",
                "api_key": cls.GEMINI_API_KEY,
                "model": cls.GEMINI_MODEL
            }
        else:
            raise ValueError(f"Unknown LLM provider: {cls.DEFAULT_LLM_PROVIDER}")
