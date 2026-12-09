import json
import os
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any, NoReturn

from dynaconf import Dynaconf
from rich import print

import tioj_problem_tools.env as env
from tioj_problem_tools.exceptions import TIOJError


def throw_info(msg: str) -> None:
    print("[bold green]Info: [/bold green]" + msg)


def throw_status(msg: str) -> None:
    print("[blue]Status: [/blue]" + msg)


def throw_warning(msg: str) -> None:
    print("[bold dark_orange]Warning: [/bold dark_orange]" + msg)


def throw_error(msg: str, exit_code: int = 1) -> NoReturn:
    """Raise an expected error for the caller to handle."""
    raise TIOJError(msg, exit_code)


def expand_settings_variable(var: str) -> str:
    return (
        var.replace("{SCRIPT_DIR}", env.SCRIPT_DIR)
        .replace("{CONFIGS_DIR}", env.CONFIGS_DIR)
        .replace("{RESOURCES_DIR}", str(env.RESOURCES))
    )


def read_file(path: str | os.PathLike[str]) -> str:
    path = os.fspath(path)
    try:
        if path.startswith("{RESOURCES_DIR}/"):
            return env.RESOURCES.joinpath(
                path.removeprefix("{RESOURCES_DIR}/")
            ).read_text(encoding="utf-8")
        path = expand_settings_variable(path)
        return Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as err:
        raise TIOJError(f"({path}) {err}") from err


def read_json(path: str | os.PathLike[str]) -> Any:
    path = expand_settings_variable(os.fspath(path))
    try:
        with open(path, encoding="utf-8") as json_file:
            return json.load(json_file)
    except (OSError, ValueError) as err:
        raise TIOJError(f"({path}) {err}") from err


def write_json(path: str | os.PathLike[str], data: Any) -> None:
    path = expand_settings_variable(os.fspath(path))
    try:
        with open(path, "w", encoding="utf-8") as json_file:
            json.dump(data, json_file)
    except (OSError, ValueError, TypeError) as err:
        raise TIOJError(f"({path}) {err}") from err


def restore_tioj_header(
    content: str, metadata: Mapping[str, Any], problem_id: str
) -> str:
    """Retarget the filename used by TIOJ's header library on a copied problem."""
    source_id = metadata.get("tioj_source_problem_id")
    if metadata.get("has_grader") and source_id:
        return content.replace(
            f"lib{int(source_id):04d}.h", f"lib{int(problem_id):04d}.h"
        )
    return content


def compress_id_list(ids: Iterable[str | int]) -> str:
    """Format a list of testdata ids the way TIOJ writes a td_list, where a run of
    consecutive ids is collapsed into 'first-last'. ['1', '2', '3', '4', '6']
    becomes '1-4,6'. The ids are sorted and deduplicated, since a range only
    makes sense on sorted input. A list holding anything that is not a plain
    number is joined as it is, rather than guessing at its meaning.

    Returns: The comma separated string.
    """
    ids = list(ids)
    if not ids:
        return ""
    if not all(str(i).strip().isdigit() for i in ids):
        return ",".join(str(i) for i in ids)

    numbers = sorted(set(int(i) for i in ids))

    groups = []
    first = last = numbers[0]
    for number in numbers[1:]:
        if number == last + 1:
            last = number
        else:
            groups.append((first, last))
            first = last = number
    groups.append((first, last))

    return ",".join(
        str(first) if first == last else f"{first}-{last}" for first, last in groups
    )


def replace_header(content: str, settings: Dynaconf) -> str:
    for header in settings.default.replace_headers:
        path = settings.default.replace_header_paths
        content = content.replace(
            f'#include "{header}"', read_file(os.path.join(path, header))
        )
    return content
