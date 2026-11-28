from __future__ import annotations

from typing import TYPE_CHECKING

from dynaconf import Dynaconf

import src.helper as helper
from src.tioj_interactor import TIOJSession

if TYPE_CHECKING:
    from src.problem_handler.problem import Problem


def upload_checker(
    problem: Problem, problem_id: str, tioj: TIOJSession, settings: Dynaconf
) -> None:
    """Update the checker of a tps problem to a TIOJ problem.

    Requires admin permission.
    """
    helper.throw_status(
        f"Uploading the checker of problem [bold]{problem.metadata['code']}[/bold] to TIOJ problem {problem_id}..."
    )

    data = {}

    checker = helper.read_file(problem.full_path(settings.path.checker))
    data[settings.tioj_instance.checker] = helper.replace_header(checker, settings)

    tioj.submit_form(settings.endpoints.edit_problem % problem_id, data=data)

    helper.throw_info(
        f"Completed upload the checker of problem [bold]{problem.metadata['code']}[/bold] to TIOJ problem {problem_id}."
    )
