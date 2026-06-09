"""Implementation of the ``hermes bundles`` CLI subcommand.

Mirrors the structure of ``hermes_cli/skills_hub.py`` but for skill
bundles. Bundles are tiny YAML files that name a set of skills to load
together via a single ``/<bundle>`` slash command.

Subcommands:
- list: show all bundles
- show: dump one bundle's contents
- create: build a new bundle from arguments or interactively
- delete: remove a bundle
- reload: re-scan the bundles directory
"""

from __future__ import annotations


def register_cli(subparser) -> None:
    """Build the ``hermes bundles`` argparse tree (no-op — backend removed)."""
    pass


def bundles_command(args) -> None:
    """Dispatch ``hermes bundles <subcommand>`` (no-op — backend removed)."""
    pass
