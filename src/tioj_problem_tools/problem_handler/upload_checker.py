from __future__ import annotations

from typing import TYPE_CHECKING

from dynaconf import Dynaconf

import tioj_problem_tools.helper as helper
from tioj_problem_tools.client import TIOJSession

if TYPE_CHECKING:
    from tioj_problem_tools.problem_handler.problem import Problem


def upload_checker(
    problem: Problem, problem_id: str, tioj: TIOJSession, settings: Dynaconf
) -> None:
    """Upload the TIOJ-compatible checker for a problem.

    Requires admin permission.
    """
    helper.throw_status(
        f"Uploading the checker of problem [bold]{problem.metadata['code']}[/bold] to TIOJ problem {problem_id}..."
    )

    data = {}

    checker = helper.read_file(problem.full_path(settings.path.checker))
    data[settings.tioj_instance.checker] = (
        helper.restore_tioj_header(checker, problem.metadata, problem_id)
        if problem.metadata.get("tioj_native_text")
        else helper.replace_header(checker, settings)
    )

    tioj.submit_form(settings.endpoints.edit_problem % problem_id, data=data)

    helper.throw_info(
        f"Completed upload the checker of problem [bold]{problem.metadata['code']}[/bold] to TIOJ problem {problem_id}."
    )
