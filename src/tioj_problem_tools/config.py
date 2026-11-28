"""Load user settings and initialize them from bundled examples."""

import os
from pathlib import Path

from dynaconf import Dynaconf

from tioj_problem_tools import env
from tioj_problem_tools.exceptions import TIOJError

CONFIG_FILES = (
    "default_settings.toml",
    "endpoints_settings.toml",
    "path_settings.toml",
    "tioj_instance_settings.toml",
)

settings = Dynaconf(
    settings_files=[str(Path(env.CONFIGS_DIR) / name) for name in CONFIG_FILES]
)


def require_configuration(config: Dynaconf) -> None:
    """Catch missing configuration before accessing it or logging in."""
    if any(
        config.get(section) is None
        for section in ("default", "endpoints", "path", "tioj_instance")
    ):
        raise TIOJError(
            f"Configuration is incomplete in {env.CONFIGS_DIR}. Run 'tioj init-config' and edit the settings."
        )


def init_config(directory: Path) -> tuple[list[str], list[str]]:
    """Create missing configuration files without overwriting existing ones."""
    created: list[str] = []
    skipped: list[str] = []
    try:
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        for resource in sorted(
            env.RESOURCES.joinpath("configs.example").iterdir(),
            key=lambda entry: entry.name,
        ):
            if not resource.is_file():
                continue
            try:
                content = resource.read_bytes()
                with open(
                    directory / resource.name,
                    "xb",
                    opener=lambda path, flags: os.open(path, flags, 0o600),
                ) as destination:
                    destination.write(content)
            except FileExistsError:
                skipped.append(resource.name)
            else:
                created.append(resource.name)
    except OSError as exc:
        raise TIOJError(
            f"Cannot initialize configuration at {directory}: {exc}"
        ) from exc
    return created, skipped
