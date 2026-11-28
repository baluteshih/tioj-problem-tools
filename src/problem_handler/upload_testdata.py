from __future__ import annotations

from os.path import basename
from typing import TYPE_CHECKING

from dynaconf import Dynaconf

import src.helper as helper
from src.problem_handler.clean_testdata import clean_testdata
from src.problem_handler.testdata import open_testcase_files, testcase_limits
from src.tioj_interactor import TIOJSession

if TYPE_CHECKING:
    from src.problem_handler.problem import Problem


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
        with open_testcase_files(name, settings) as files:
            tioj.submit_form(
                settings.endpoints.create_testdata % problem_id, data=data, files=files
            )

    helper.throw_info(
        f"Completed upload the testdata of problem [bold]{problem.metadata['code']}[/bold] to TIOJ problem {problem_id}."
    )
