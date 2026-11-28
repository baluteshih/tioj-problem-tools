"""Resolve user configuration and bundled resource locations."""

import os
from importlib.resources import files
from pathlib import Path


def get_config_dir() -> Path:
    """Use an explicit directory, then XDG_CONFIG_HOME, then ~/.config."""
    if config_dir := os.environ.get("CONFIGS_DIR"):
        return Path(config_dir).expanduser().resolve()
    xdg = os.environ.get("XDG_CONFIG_HOME")
    config_home = Path(xdg).expanduser() if xdg else Path.home() / ".config"
    # XDG paths must be absolute; otherwise use the standard fallback.
    if not config_home.is_absolute():
        config_home = Path.home() / ".config"
    return config_home / "tioj-problem-tools"


RESOURCES = files("tioj_problem_tools").joinpath("resources")
CONFIGS_DIR = str(get_config_dir())
# Old configurations use {SCRIPT_DIR}/files; the packaged resources have the
# same layout. An explicit SCRIPT_DIR override continues to work.
SCRIPT_DIR = os.environ.get("SCRIPT_DIR") or str(RESOURCES)
