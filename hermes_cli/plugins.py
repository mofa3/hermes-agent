"""Plugin system stubs — plugin system has been removed."""

from typing import Any, Callable, Dict, List, Optional, Set

VALID_HOOKS: Set[str] = set()

def discover_plugins() -> None:
    pass

def _ensure_plugins_discovered() -> None:
    pass

def has_hook(name: str) -> bool:
    return False

def invoke_hook(name: str, **kwargs: Any) -> List[Any]:
    return []

def get_plugin_manager() -> Any:
    class _NoopManager:
        _cli_ref: Any = None
        _cli_commands: Dict[str, Any] = {}
        def list_plugins(self) -> List[Dict]:
            return []
    return _NoopManager()

def get_plugin_toolsets() -> List[Any]:
    return []

def get_plugin_commands() -> Dict[str, Any]:
    return {}

def get_plugin_auxiliary_tasks() -> List[Any]:
    return []

def get_plugin_context_engine() -> Optional[Any]:
    return None

def get_pre_tool_call_block_message(*args: Any, **kwargs: Any) -> Optional[str]:
    return None

def get_plugin_command_handler(name: str) -> Optional[Callable]:
    return None

def resolve_plugin_command_result(result: Any) -> Optional[str]:
    return None

def get_bundled_plugins_dir() -> Any:
    from pathlib import Path
    return Path("/dev/null")
