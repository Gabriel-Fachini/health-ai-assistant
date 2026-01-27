"""Configuration management for Health AI Assistant."""

import os
import logging
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

logger = logging.getLogger(__name__)


class Config:
    """Centralized configuration with validation."""
    
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")
    
    # LLM configuration (provider-agnostic with LiteLLM)
    # Format: "provider/model" (e.g., "anthropic/claude-3-sonnet") or just "model" for OpenAI
    LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4.1-nano")
    
    # Optional: Comma-separated fallback models (e.g., "anthropic/claude-3-sonnet,gpt-4")
    LLM_FALLBACK_MODELS = os.getenv("LLM_FALLBACK_MODELS")
    
    # OpenAI configuration (for backward compatibility)
    OPENAI_MODEL = "gpt-4.1-nano"
    OPENAI_TEMPERATURE = 0.5
    
    @classmethod
    def validate(cls) -> None:
        """Validate that all required environment variables are set.
        
        Raises:
            EnvironmentError: If required API keys are missing
        """
        missing_keys = []
        
        if not cls.OPENAI_API_KEY:
            missing_keys.append("OPENAI_API_KEY")
        if not cls.GOOGLE_MAPS_API_KEY:
            missing_keys.append("GOOGLE_MAPS_API_KEY")
        
        if missing_keys:
            error_msg = f"Missing required environment variables: {', '.join(missing_keys)}"
            logger.error(error_msg)
            raise EnvironmentError(error_msg)
        
        logger.info("Configuration validated successfully")


def setup_logging(level: int = logging.WARNING) -> None:
    """Configure logging for the application.
    
    Logs are written to a file only, not displayed during conversation.
    
    Args:
        level: Logging level (default: WARNING - only errors shown via logger)
    """
    # Configure logging to file only, not to console
    logging.basicConfig(
        level=logging.INFO,  # Always capture INFO level in file
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        filename='health_ai.log',
        filemode='a'
    )
