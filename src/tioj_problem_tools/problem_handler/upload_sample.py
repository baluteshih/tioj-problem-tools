from __future__ import annotations

from typing import TYPE_CHECKING

from dynaconf import Dynaconf

import tioj_problem_tools.helper as helper
from tioj_problem_tools.client import TIOJSession
from tioj_problem_tools.problem_handler.clean_sample import clean_sample

if TYPE_CHECKING:
    from tioj_problem_tools.problem_handler.problem import Problem


def upload_sample(
    problem: Problem, problem_id: str, tioj: TIOJSession, settings: Dynaconf
) -> None:
    """Update the sample testcases of a tps problem to a TIOJ problem.

    Requires admin permission.
    """
    helper.throw_status(
        f"Uploading the sample of problem [bold]{problem.metadata['code']}[/bold] to TIOJ problem {problem_id}..."
    )

    clean_sample(problem_id, tioj, settings)

    data = {}

    for i, name in enumerate(problem.samples):
        data[settings.tioj_instance.sample_input % i] = helper.read_file(
            name + settings.path.input_suffix
        )
        data[settings.tioj_instance.sample_destroy % i] = "false"
        data[settings.tioj_instance.sample_output % i] = helper.read_file(
            name + settings.path.output_suffix
        )

    tioj.submit_form(settings.endpoints.edit_problem % problem_id, data=data)

    helper.throw_info(
        f"Completed upload the sample of problem [bold]{problem.metadata['code']}[/bold] to TIOJ problem {problem_id}."
    )
