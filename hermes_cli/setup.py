"""Thin compatibility module re-exporting CLI output helpers.

Originally a standalone interactive setup wizard (~1500 lines). After the wizard
was removed, other modules still import ``prompt_choice`` and the print helpers
from here. This module re-exports the shared functions from ``cli_output.py`` and
keeps the ``prompt_choice`` implementation that delegates to curses.
"""

import sys

from hermes_cli.cli_output import (
    print_error,
    print_header,
    print_info,
    print_success,
    print_warning,
    prompt,
    prompt_yes_no,
)
from hermes_cli.colors import Colors, color


def _curses_prompt_choice(
    question: str,
    choices: list,
    default: int = 0,
    description: str | None = None,
) -> int:
    """Single-select menu using curses. Delegates to curses_radiolist."""
    from hermes_cli.curses_ui import curses_radiolist

    return curses_radiolist(
        question, choices, selected=default, cancel_returns=-1, description=description
    )


def prompt_choice(
    question: str,
    choices: list,
    default: int = 0,
    description: str | None = None,
) -> int:
    """Prompt for a choice from a list with arrow key navigation.

    Escape keeps the current default (skips the question).
    Ctrl+C exits the wizard.
    """
    idx = _curses_prompt_choice(question, choices, default, description=description)
    if idx >= 0:
        if idx == default:
            print_info("  Skipped (keeping current)")
            print()
            return default
        print()
        return idx

    print(color(question, Colors.YELLOW))
    for i, choice in enumerate(choices):
        marker = "●" if i == default else "○"
        if i == default:
            print(color(f"  {marker} {choice}", Colors.GREEN))
        else:
            print(f"  {marker} {choice}")

    print_info(f"  Enter for default ({default + 1})  Ctrl+C to exit")

    while True:
        try:
            value = input(
                color(f"  Select [1-{len(choices)}] ({default + 1}): ", Colors.DIM)
            )
            if not value:
                return default
            idx = int(value) - 1
            if 0 <= idx < len(choices):
                return idx
            print_error(f"Please enter a number between 1 and {len(choices)}")
        except ValueError:
            print_error("Please enter a number")
        except (KeyboardInterrupt, EOFError):
            print()
            sys.exit(1)


def _run_xai_oauth_login_from_setup() -> bool:
    """Stub — always returns False."""
    return False


def _setup_webhooks():
    """Stub — webhook setup flow removed."""


def _setup_wecom_stub():
    """Stub — WeCom setup flow removed."""


def _setup_standard_platform(platform: dict):
    """Stub — standard platform setup flow removed."""
    print_info(f"  {platform.get('label', 'Unknown')} setup is not available.")
