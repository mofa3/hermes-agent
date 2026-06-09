"""Hermes execution environment backends — server deployment.

Each backend provides the same interface (BaseEnvironment ABC) for running
shell commands in a specific execution context: local (dev) or Docker (prod).

The terminal_tool.py factory (_create_environment) selects the backend
based on the TERMINAL_ENV configuration.
"""

from tools.environments.base import BaseEnvironment

__all__ = ["BaseEnvironment"]
