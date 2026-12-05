from __future__ import annotations

from os.path import basename
from typing import TYPE_CHECKING

from dynaconf import Dynaconf

import tioj_problem_tools.helper as helper
from tioj_problem_tools.client import TIOJSession
from tioj_problem_tools.problem_handler.clean_testdata import clean_testdata
from tioj_problem_tools.problem_handler.testdata import (
    open_testcase_files,
    testcase_limits,
)

if TYPE_CHECKING:
    from tioj_problem_tools.problem_handler.problem import Problem


def upload_testdata(
    problem: Problem, problem_id: str, tioj: TIOJSession, settings: Dynaconf
) -> None:
    """Update the testcases of a tps problem to a TIOJ problem.

    Requires admin permission.
    """
    helper.throw_status(
        f"Uploading the testdata of problem [bold]{problem.metadata['code']}[/bold] to TIOJ problem {problem_id}..."
    )

    clean_testdata(problem_id, tioj, settings)

    data = testcase_limits(problem.metadata, settings)
    for name in problem.testdata:
        helper.throw_status(f"Uploading testcase {basename(name)}...")
        with open_testcase_files(name, settings, problem) as files:
            tioj.submit_form(
                settings.endpoints.create_testdata % problem_id, data=data, files=files
            )

    helper.throw_info(
        f"Completed upload the testdata of problem [bold]{problem.metadata['code']}[/bold] to TIOJ problem {problem_id}."
    )
