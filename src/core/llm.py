"""LLM factory — returns the configured provider's chat model.

Set LLM_PROVIDER in .env to switch:
  - openai    → ChatOpenAI (default)
  - anthropic → ChatAnthropic (Claude)
  - ollama    → ChatOllama (local)
"""

from functools import lru_cache
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel

from src.core.config import settings


@lru_cache(maxsize=1)
def get_llm() -> BaseChatModel:
    provider = settings.llm_provider.lower()

    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            model=settings.anthropic_model,
            api_key=settings.anthropic_api_key,
            temperature=0.2,
        )

    if provider == "ollama":
        from langchain_community.chat_models import ChatOllama
        return ChatOllama(
            model=settings.ollama_model,
            base_url=settings.ollama_base_url,
            temperature=0.2,
        )

    # Default: OpenAI
    from langchain_openai import ChatOpenAI
    return ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        temperature=0.2,
    )


def reload_llm() -> BaseChatModel:
    """Clear cache and re-instantiate the LLM (useful after config change)."""
    get_llm.cache_clear()
    return get_llm()
