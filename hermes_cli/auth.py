"""
Enterprise provider resolution — config-driven, OpenAI + Anthropic protocol only.

Providers are configured via config.yaml or environment variables.
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class ProviderConfig:
    """Describes a known inference provider."""

    id: str
    name: str
    auth_type: str
    inference_base_url: str = ""
    api_key_env_vars: tuple = ()
    base_url_env_var: str = ""


PROVIDER_REGISTRY: Dict[str, ProviderConfig] = {
    "openrouter": ProviderConfig(
        id="openrouter",
        name="OpenRouter",
        auth_type="api_key",
        inference_base_url="https://openrouter.ai/api/v1",
        api_key_env_vars=("OPENROUTER_API_KEY",),
        base_url_env_var="OPENROUTER_BASE_URL",
    ),
    "anthropic": ProviderConfig(
        id="anthropic",
        name="Anthropic",
        auth_type="api_key",
        inference_base_url="https://api.anthropic.com",
        api_key_env_vars=("ANTHROPIC_API_KEY", "ANTHROPIC_TOKEN"),
        base_url_env_var="ANTHROPIC_BASE_URL",
    ),
    "openai-api": ProviderConfig(
        id="openai-api",
        name="OpenAI API",
        auth_type="api_key",
        inference_base_url="https://api.openai.com/v1",
        api_key_env_vars=("OPENAI_API_KEY",),
        base_url_env_var="OPENAI_BASE_URL",
    ),
    "custom": ProviderConfig(
        id="custom",
        name="Custom Endpoint",
        auth_type="api_key",
        inference_base_url="",
        api_key_env_vars=("CUSTOM_API_KEY", "OPENAI_API_KEY", "OPENROUTER_API_KEY"),
        base_url_env_var="CUSTOM_BASE_URL",
    ),
}

try:
    from providers import list_providers as _lp
    for _pp in _lp():
        if _pp.name not in PROVIDER_REGISTRY:
            PROVIDER_REGISTRY[_pp.name] = ProviderConfig(
                id=_pp.name,
                name=_pp.name,
                auth_type=_pp.auth_type or "api_key",
                inference_base_url=_pp.base_url or "",
                api_key_env_vars=tuple(_pp.api_key_env_vars or ()),
                base_url_env_var=_pp.base_url_env_var or "",
            )
except Exception:
    pass


# Legacy constants — still referenced by runtime_provider, credential_pool, et al.
# Will be removed when those modules are refactored per enterprise plan.
DEFAULT_XAI_OAUTH_BASE_URL = "https://api.x.ai/v1"
DEFAULT_CODEX_BASE_URL = "https://chatgpt.com/backend-api/codex"
DEFAULT_QWEN_BASE_URL = "https://portal.qwen.ai/v1"
DEFAULT_NOUS_INFERENCE_URL = "https://inference-api.nousresearch.com/v1"
CODEX_ACCESS_TOKEN_REFRESH_SKEW_SECONDS = 120


class AuthError(RuntimeError):
    """Structured auth error."""

    def __init__(
        self,
        message: str,
        *,
        provider: str = "",
        code: Optional[str] = None,
        relogin_required: bool = False,
    ) -> None:
        super().__init__(message)
        self.provider = provider
        self.code = code
        self.relogin_required = relogin_required


_PLACEHOLDER_VALUES = {
    "*", "**", "***",
    "changeme", "your_api_key", "your_api_key_here", "your-api-key",
    "placeholder", "example", "dummy", "null", "none",
}


def has_usable_secret(value: Any, *, min_length: int = 4) -> bool:
    """Return True when a value looks like a real API key."""
    if not isinstance(value, str):
        return False
    cleaned = value.strip()
    if len(cleaned) < min_length:
        return False
    if cleaned.lower() in _PLACEHOLDER_VALUES:
        return False
    return True


def _resolve_provider_secret(provider_id: str, pconfig: ProviderConfig) -> tuple:
    """Resolve an API-key provider's token from environment variables."""
    from hermes_cli.config import get_env_value

    for env_var in pconfig.api_key_env_vars:
        val = (get_env_value(env_var) or "").strip()
        if has_usable_secret(val):
            return val, env_var
    return "", ""


def resolve_api_key_provider_credentials(provider_id: str) -> Dict[str, Any]:
    """Resolve API key and base URL for a provider from environment/config."""
    pconfig = PROVIDER_REGISTRY.get(provider_id)
    if not pconfig or pconfig.auth_type != "api_key":
        raise AuthError(
            f"Provider '{provider_id}' is not an API-key provider.",
            provider=provider_id,
            code="invalid_provider",
        )

    api_key, key_source = _resolve_provider_secret(provider_id, pconfig)

    env_url = ""
    if pconfig.base_url_env_var:
        env_url = os.getenv(pconfig.base_url_env_var, "").strip()

    base_url = env_url.rstrip("/") or pconfig.inference_base_url

    return {
        "provider": provider_id,
        "api_key": api_key,
        "base_url": base_url.rstrip("/"),
        "source": key_source or "default",
    }


def resolve_provider(
    requested: Optional[str] = None,
    *,
    explicit_api_key: Optional[str] = None,
    explicit_base_url: Optional[str] = None,
) -> str:
    """Determine which inference provider to use.

    Priority:
    1. Explicit request (openrouter, anthropic, openai-api, custom)
    2. OPENROUTER_API_KEY or OPENAI_API_KEY env → openrouter
    3. ANTHROPIC_API_KEY env → anthropic
    4. Fallback: raise AuthError
    """
    normalized = (requested or "auto").strip().lower()

    _ALIASES = {
        "claude": "anthropic", "claude-code": "anthropic",
        "openai": "openai-api",
    }
    normalized = _ALIASES.get(normalized, normalized)

    if normalized in PROVIDER_REGISTRY:
        return normalized
    if normalized != "auto":
        raise AuthError(
            f"Unknown provider '{normalized}'. Available: {', '.join(PROVIDER_REGISTRY)}",
            code="invalid_provider",
        )

    if explicit_api_key or explicit_base_url:
        return "openrouter"

    if has_usable_secret(os.getenv("OPENROUTER_API_KEY")) or has_usable_secret(os.getenv("OPENAI_API_KEY")):
        return "openrouter"

    if has_usable_secret(os.getenv("ANTHROPIC_API_KEY")):
        return "anthropic"

    for pid, pconfig in PROVIDER_REGISTRY.items():
        if pconfig.auth_type != "api_key":
            continue
        for env_var in pconfig.api_key_env_vars:
            if has_usable_secret(os.getenv(env_var, "")):
                return pid

    raise AuthError(
        "No inference provider configured. Set OPENROUTER_API_KEY, "
        "ANTHROPIC_API_KEY, or OPENAI_API_KEY.",
        code="no_provider_configured",
    )


def get_api_key_provider_status(provider_id: str) -> Dict[str, Any]:
    """Status snapshot for API-key providers."""
    pconfig = PROVIDER_REGISTRY.get(provider_id)
    if not pconfig or pconfig.auth_type != "api_key":
        return {"configured": False}

    api_key, key_source = _resolve_provider_secret(provider_id, pconfig)

    env_url = ""
    if pconfig.base_url_env_var:
        env_url = os.getenv(pconfig.base_url_env_var, "").strip()

    return {
        "configured": bool(api_key),
        "provider": provider_id,
        "name": pconfig.name,
        "key_source": key_source,
        "base_url": env_url or pconfig.inference_base_url,
        "logged_in": bool(api_key),
    }


def get_auth_status(provider_id: Optional[str] = None) -> Dict[str, Any]:
    """Auth status dispatcher — API-key providers only."""
    target = (provider_id or "").strip().lower()
    if not target:
        return {"logged_in": False}

    pconfig = PROVIDER_REGISTRY.get(target)
    if pconfig and pconfig.auth_type == "api_key":
        return get_api_key_provider_status(target)

    return {"logged_in": False}


def get_anthropic_key() -> str:
    """Return the first Anthropic API key found in environment."""
    return (
        os.environ.get("ANTHROPIC_API_KEY", "")
        or os.environ.get("ANTHROPIC_TOKEN", "")
    )


def is_provider_explicitly_configured(provider_id: str) -> bool:
    """Enterprise mode: config is always authoritative."""
    pconfig = PROVIDER_REGISTRY.get(provider_id)
    if pconfig and pconfig.auth_type == "api_key":
        for env_var in pconfig.api_key_env_vars:
            if has_usable_secret(os.getenv(env_var, "")):
                return True
    try:
        from hermes_cli.config import load_config
        cfg = load_config()
        model_cfg = cfg.get("model")
        if isinstance(model_cfg, dict):
            if (model_cfg.get("provider") or "").strip().lower() == provider_id:
                return True
    except Exception:
        pass
    return False


# =============================================================================
# Stubs — required by agent/credential_pool.py top-level imports (cascades to
# 7+ modules).  These are no-ops in enterprise mode and will be removed when
# credential_pool.py is refactored per the enterprise transformation plan.
# =============================================================================

def _load_auth_store(auth_file=None) -> dict:
    return {}

def _save_auth_store(auth_store: dict) -> None:
    return

def _load_provider_state(auth_store: dict, provider_id: str) -> Optional[dict]:
    return None

def _save_provider_state(auth_store: dict, provider_id: str, state: dict) -> None:
    return

def _store_provider_state(provider_id: str, state: dict, *, auth_store=None) -> None:
    return

def _auth_store_lock(timeout_seconds: float = 15.0):
    import contextlib
    return contextlib.nullcontext()

def _decode_jwt_claims(token: Any) -> dict:
    return {}

def _codex_access_token_is_expiring(access_token: Any, skew_seconds: int) -> bool:
    return True

def read_credential_pool(provider_id: Optional[str] = None) -> list:
    return []

def write_credential_pool(provider_id: str, entries: list) -> None:
    return

def _resolve_kimi_base_url(api_key: str, default_url: str, env_override: str) -> str:
    return env_override or default_url

def _resolve_zai_base_url(api_key: str, default_url: str, env_override: str) -> str:
    return env_override or default_url


def _agent_key_is_usable(state, min_ttl_seconds: int) -> bool:
    """Server deployment: no Nous agent keys."""
    return False


def resolve_nous_runtime_credentials(**kw):
    raise AuthError("Nous Portal not available in server deployment", code="nous_unavailable")

def resolve_codex_runtime_credentials(**kw):
    raise AuthError("Codex not available", code="codex_unavailable")

def resolve_xai_oauth_runtime_credentials():
    raise AuthError("xAI OAuth not available", code="xai_unavailable")

def resolve_minimax_oauth_runtime_credentials():
    raise AuthError("MiniMax OAuth not available", code="minimax_unavailable")

def _read_codex_tokens():
    raise AuthError("Codex not available", code="codex_unavailable")

def resolve_qwen_runtime_credentials():
    raise AuthError("Qwen OAuth not available", code="qwen_unavailable")

def resolve_external_process_provider_credentials(provider: str):
    raise AuthError(f"'{provider}' not available", code="external_unavailable")

def format_auth_error(error) -> str:
    return str(error)
