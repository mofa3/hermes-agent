"""Nous Portal subscription — stub for server deployment.

Server deployments configure tools directly in config.yaml.
No Nous Portal subscription dependency.
"""

from typing import Any, Dict, Optional


def get_nous_subscription_features() -> Dict[str, Any]:
    return {}


def apply_nous_managed_defaults(config: dict) -> None:
    pass


def prompt_enable_tool_gateway() -> bool:
    return False
