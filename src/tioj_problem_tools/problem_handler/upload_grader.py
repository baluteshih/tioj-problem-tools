from __future__ import annotations

from typing import TYPE_CHECKING

from dynaconf import Dynaconf

import tioj_problem_tools.helper as helper
from tioj_problem_tools.client import TIOJSession

if TYPE_CHECKING:
    from tioj_problem_tools.problem_handler.problem import Problem


def upload_grader(
    problem: Problem, problem_id: str, tioj: TIOJSession, settings: Dynaconf
) -> None:
    """Upload the header and grader for a TIOJ problem.

    Requires admin permission.
    """
    helper.throw_status(
        f"Uploading the header and grader of problem [bold]{problem.metadata['code']}[/bold] to TIOJ problem {problem_id}..."
    )

    data = {}

    header = helper.read_file(
        problem.full_path(settings.path.header % problem.metadata["code"])
    )
    data[settings.tioj_instance.header] = (
        helper.restore_tioj_header(header, problem.metadata, problem_id)
        if problem.metadata.get("tioj_native_text")
        else helper.replace_header(header, settings)
    )
    grader = helper.read_file(problem.full_path(settings.path.grader))
    data[settings.tioj_instance.grader] = (
        helper.restore_tioj_header(grader, problem.metadata, problem_id)
        if problem.metadata.get("tioj_native_text")
        else helper.replace_header(grader, settings)
    )

    tioj.submit_form(settings.endpoints.edit_problem % problem_id, data=data)

    helper.throw_info(
        f"Completed upload the header and grader of problem [bold]{problem.metadata['code']}[/bold] to TIOJ problem {problem_id}."
    )
