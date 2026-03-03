from openai import AsyncOpenAI
import logging
from backend.config import settings

logger = logging.getLogger(__name__)

class OpenAIClientService:
    """OpenAI client service — routes through LiteLLM proxy when configured."""

    def __init__(self):
        self._client = None

    @property
    def client(self) -> AsyncOpenAI:
        """Get or create client. Uses LiteLLM proxy if LITELLM_PROXY_URL is set."""
        if self._client is None:
            if settings.litellm_proxy_url and settings.litellm_master_key:
                logger.info(f"Using LiteLLM proxy: {settings.litellm_proxy_url}")
                self._client = AsyncOpenAI(
                    api_key=settings.litellm_master_key,
                    base_url=settings.litellm_proxy_url,
                )
            else:
                if not settings.openai_api_key or settings.openai_api_key == "placeholder":
                    logger.warning("No LITELLM_PROXY_URL and no valid OPENAI_API_KEY — AI features will fail.")
                self._client = AsyncOpenAI(api_key=settings.openai_api_key)
        return self._client


# Global instance
openai_client_service = OpenAIClientService()


def get_openai_client():
    """Get the OpenAI client instance"""
    return openai_client_service.client
