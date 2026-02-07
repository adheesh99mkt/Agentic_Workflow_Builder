import os
from openai import AsyncOpenAI
from functools import lru_cache
import logging

logger = logging.getLogger(__name__)

@lru_cache()
def get_openai_client() -> AsyncOpenAI:
    """
    Get or create OpenAI client instance
    Uses LRU cache to reuse the client
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        logger.warning("OPENAI_API_KEY not found in environment variables. AI features may fail.")
    
    return AsyncOpenAI(api_key=api_key)
