"""
Shared ID generation for sessions and conversation turns.

Session ID: 6-char alphanumeric (lowercase + digits, 36 chars, ~2.1B space).
Turn ID:    10-char alphanumeric (36^10 ≈ 3.6 × 10^15 space).

This module only generates IDs. Context propagation (thread + async safe)
lives in ``hermes_logging`` — see set_session_context, set_turn_id,
session_log_context, and turn_log_context there.
"""

import secrets
import string

_ALPHABET = string.ascii_lowercase + string.digits  # 36 chars


def make_id(n: int = 8) -> str:
    """Return a random *n*-character alphanumeric identifier."""
    return "".join(secrets.choice(_ALPHABET) for _ in range(n))


def make_session_id() -> str:
    """Return a 6-char session ID."""
    return make_id(6)


def make_turn_id() -> str:
    """Return a 10-char turn ID."""
    return make_id(10)
