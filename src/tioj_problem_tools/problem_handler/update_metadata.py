from __future__ import annotations

from dynaconf import Dynaconf

import tioj_problem_tools.helper as helper
from tioj_problem_tools.client import TIOJSession


def update_metadata(
    problem_id: str, attribute: str, content: str, tioj: TIOJSession, settings: Dynaconf
) -> None:
    """Update a single attribute of a TIOJ problem. The attribute should be listed
    in settings.tioj_instance.auto_parse.

    Requires admin permission.
    """
    if not problem_id.isdigit():
        helper.throw_error("problem_id must be digits")
    problem_id = str(int(problem_id))

    helper.throw_status(f"Updating metadata of TIOJ problem {problem_id}...")

    if attribute not in settings.tioj_instance.auto_parse:
        helper.throw_error(
            f"Cannot find attribute {attribute} in tioj_instance_settings.toml/tioj_instance.auto_parse."
        )

    data = {settings.tioj_instance.auto_parse[attribute]: content}

    tioj.submit_form(settings.endpoints.edit_problem % problem_id, data=data)

    helper.throw_info(
        f"Completed update the attribute [bold]{attribute}[/bold] of TIOJ problem {problem_id}."
    )
