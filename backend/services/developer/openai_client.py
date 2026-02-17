from functools import lru_cache
from openai import AsyncOpenAI
import logging
from backend.config import settings

logger = logging.getLogger(__name__)

class OpenAIClientService:
    """OpenAI client service with caching support"""
    
    def __init__(self):
        self._client = None
        self._api_key = settings.openai_api_key
        if not self._api_key:
            logger.warning("OPENAI_API_KEY not found in environment variables. AI features may fail.")
    
    @property
    def client(self) -> AsyncOpenAI:
        """Get or create OpenAI client instance"""
        if self._client is None:
            self._client = AsyncOpenAI(api_key=self._api_key)
        return self._client


# Global instance
openai_client_service = OpenAIClientService()


def get_openai_client():
    """Get the OpenAI client instance"""
    return openai_client_service.client
