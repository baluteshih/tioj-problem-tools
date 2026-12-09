from __future__ import annotations

import re

from dynaconf import Dynaconf

import tioj_problem_tools.helper as helper
from tioj_problem_tools.client import TIOJSession


def clean_subtasks_data(
    problem_id: str,
    tioj: TIOJSession,
    settings: Dynaconf,
    *,
    destroy_regex: str | None = None,
) -> None:
    """Remove all the subtasks' data of a TIOJ problem.

    Returns: None

    Requires admin permission.
    """
    helper.throw_status(f"Cleaning the subtasks' data of TIOJ problem {problem_id}...")

    data = {}

    form_data, submit_endpoint = tioj.get_form(
        settings.endpoints.edit_problem % problem_id
    )

    regex = destroy_regex or settings.tioj_instance.subtasks_data_destroy_regex
    for column in form_data:
        if re.match(regex, column) is not None:
            data[column] = 1

    tioj.submit_form(settings.endpoints.edit_problem % problem_id, data=data)
