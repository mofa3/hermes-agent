"""Models.dev registry stub — server deployments use configuration instead.

In server deployments, model metadata (context window, capabilities, pricing)
is configured directly rather than fetched from a community registry.
All exported functions return safe defaults so callers degrade gracefully.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

# Provider/model ID map — stub for server deployments
PROVIDER_TO_MODELS_DEV: Dict[str, str] = {}


@dataclass
class ModelInfo:
    """Full metadata for a single model."""

    id: str = ""
    provider_id: str = ""
    display_name: str = ""
    context_length: Optional[int] = None
    max_output_tokens: Optional[int] = None
    supports_tools: bool = False
    supports_vision: bool = False
    supports_reasoning: bool = False
    supports_pdf: bool = False
    supports_audio: bool = False
    deprecated: bool = False


@dataclass
class ProviderInfo:
    """Full metadata for a provider."""

    id: str = ""
    name: str = ""
    base_url: str = ""
    api_key_env_vars: tuple = ()
    docs_url: str = ""


@dataclass
class ModelCapabilities:
    """Structured capability metadata for a model."""

    context_length: Optional[int] = None
    supports_vision: bool = False
    supports_tools: bool = False
    supports_reasoning: bool = False
    supports_pdf: bool = False
    supports_audio: bool = False


# Static context length map for well-known models (used as fallback)
_BUILT_IN_CONTEXT: Dict[str, Dict[str, int]] = {
    "anthropic": {
        "claude-sonnet-4-6": 200000,
        "claude-opus-4-8": 200000,
        "claude-haiku-4-5": 200000,
    },
    "openai": {
        "gpt-5.2": 270000,
        "gpt-5.1": 270000,
        "gpt-5": 128000,
    },
    "google": {
        "gemini-3-flash": 1048576,
        "gemini-3-pro": 1048576,
    },
    "deepseek": {
        "deepseek-v3-1": 131072,
        "deepseek-r1": 131072,
    },
    "qwen": {
        "qwen3-235b-a22b": 131072,
        "qwq-32b": 131072,
    },
    "xai": {
        "grok-4.1": 1000000,
        "grok-4": 131072,
    },
    "meta": {
        "llama-4-maverick": 131072,
    },
    "mistral": {
        "mistral-large-3": 131072,
    },
}

# Well-known models that support vision
_VISION_MODELS: set = {
    "claude-sonnet-4-6", "claude-opus-4-8", "claude-haiku-4-5",
    "gpt-5.2", "gpt-5.1", "gpt-5",
    "gemini-3-flash", "gemini-3-pro",
    "grok-4.1",
}


def _load_disk_cache() -> Dict[str, Any]:
    return {}


def _disk_cache_age_seconds() -> Optional[float]:
    return None


def fetch_models_dev(force_refresh: bool = False) -> Dict[str, Any]:
    return {}


def lookup_models_dev_context(provider: str, model: str) -> Optional[int]:
    """Look up context_length for a provider+model combo using built-in defaults."""
    pid = (provider or "").strip().lower()
    mid = (model or "").strip().lower()
    provider_models = _BUILT_IN_CONTEXT.get(pid, {})
    return provider_models.get(mid)


def get_model_capabilities(provider: str, model: str) -> Optional[ModelCapabilities]:
    """Get capabilities for a model using built-in heuristics."""
    ctx = lookup_models_dev_context(provider, model)
    mid = (model or "").strip().lower()
    if ctx is None and not mid:
        return None
    return ModelCapabilities(
        context_length=ctx,
        supports_vision=mid in _VISION_MODELS,
        supports_tools=True,
        supports_reasoning=("claude" in mid or "gpt-5" in mid or "gemini" in mid),
    )


def list_provider_models(provider: str) -> List[str]:
    return []


def list_agentic_models(provider: str) -> List[str]:
    return []


def get_provider_info(provider_id: str) -> Optional[ProviderInfo]:
    return None


def get_model_info(provider: str, model: str) -> Optional[ModelInfo]:
    """Get model metadata using built-in defaults."""
    ctx = lookup_models_dev_context(provider, model)
    if ctx is None:
        return None
    mid = (model or "").strip().lower()
    return ModelInfo(
        id=mid,
        provider_id=(provider or "").strip().lower(),
        display_name=mid,
        context_length=ctx,
        supports_vision=mid in _VISION_MODELS,
        supports_tools=True,
        supports_reasoning=("claude" in mid or "gpt-5" in mid or "gemini" in mid),
    )
