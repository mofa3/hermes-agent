"""Codex models — stub for server deployment."""

DEFAULT_CODEX_MODELS: list[str] = []


def _add_forward_compat_models(existing: list[str]) -> list[str]:
    return existing


def get_codex_model_ids(*, access_token: str = "") -> list[str]:
    return []
