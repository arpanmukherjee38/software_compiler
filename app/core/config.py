"""
Core Configuration Module

Manages environment variables, API keys, and global application settings.
"""

import os
from dotenv import load_dotenv
from typing import Optional

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Application settings loaded from environment."""
    
    # API Configuration
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    
    # Model Configuration
    MODEL_SONNET: str = "claude-3-5-sonnet-20241022"  # For reasoning tasks
    MODEL_HAIKU: str = "claude-3-5-haiku-20241022"   # For structured generation
    
    # Temperature and token settings
    TEMPERATURE_REASONING: float = 0.7  # Higher for creative reasoning
    TEMPERATURE_STRUCTURED: float = 0.2  # Lower for deterministic outputs
    
    MAX_TOKENS_STAGE1: int = 2000  # Intent extraction
    MAX_TOKENS_STAGE2: int = 3000  # System design
    MAX_TOKENS_STAGE3_UI: int = 2000  # UI schema
    MAX_TOKENS_STAGE3_API: int = 2500  # API schema
    MAX_TOKENS_STAGE3_DB: int = 2000  # Database schema
    MAX_TOKENS_STAGE3_AUTH: int = 1500  # Auth rules
    
    # Repair loop settings
    MAX_REPAIR_ATTEMPTS: int = 2
    REPAIR_TEMPERATURE: float = 0.5
    
    # FastAPI Configuration
    APP_TITLE: str = "Software Generation Compiler"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Database Configuration
    SQLITE_DB_PATH: str = os.getenv("SQLITE_DB_PATH", ":memory:")
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    @classmethod
    def validate(cls) -> None:
        """Validate that all required settings are configured."""
        if not cls.ANTHROPIC_API_KEY:
            raise ValueError(
                "ANTHROPIC_API_KEY environment variable is not set. "
                "Please set it before running the application."
            )


def get_settings() -> Settings:
    """Get application settings singleton."""
    return Settings()
