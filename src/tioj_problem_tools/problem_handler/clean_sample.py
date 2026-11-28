from __future__ import annotations

import re

from dynaconf import Dynaconf

import tioj_problem_tools.helper as helper
from tioj_problem_tools.client import TIOJSession


def clean_sample(problem_id: str, tioj: TIOJSession, settings: Dynaconf) -> None:
    """Remove all the sample testcase of a TIOJ problem.

    Returns: None

    Requires admin permission.
    """
    helper.throw_status(f"Cleaning the sample of TIOJ problem {problem_id}...")

    data = {}

    form_data, submit_endpoint = tioj.get_form(
        settings.endpoints.edit_problem % problem_id
    )

    for column in form_data:
        if re.match(settings.tioj_instance.sample_destroy_regex, column) is not None:
            data[column] = 1

    tioj.submit_form(settings.endpoints.edit_problem % problem_id, data=data)
