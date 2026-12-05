from __future__ import annotations

from os.path import basename
from typing import TYPE_CHECKING

from dynaconf import Dynaconf

import tioj_problem_tools.helper as helper
from tioj_problem_tools.client import TIOJSession
from tioj_problem_tools.problem_handler.get_data_endpointmap import get_data_endpointmap
from tioj_problem_tools.problem_handler.testdata import (
    open_testcase_files,
    testcase_limits,
)

if TYPE_CHECKING:
    from tioj_problem_tools.problem_handler.problem import Problem


def update_testcase(
    problem: Problem,
    problem_id: str,
    tioj: TIOJSession,
    settings: Dynaconf,
    update_file: bool = True,
) -> None:
    """Update the testcases of a tps problem to a TIOJ problem. When update_file is
    False, the function will only update the metadata of testcases (e.g. time
    limit).

    Requires admin permission.
    """
    helper.throw_status(
        f"Updating the testcase of problem [bold]{problem.metadata['code']}[/bold] to TIOJ problem {problem_id}..."
    )

    data_endpointmap = get_data_endpointmap(problem_id, tioj, settings)

    data = testcase_limits(problem.metadata, settings)
    for name in problem.testdata:
        helper.throw_status(f"Updating testcase {basename(name)}...")
        if basename(name) in data_endpointmap:
            for endpoint in data_endpointmap[basename(name)]:
                if update_file:
                    with open_testcase_files(name, settings, problem) as files:
                        tioj.submit_form(endpoint, data=data, deldata=[], files=files)
                else:
                    dummy_file = ("", "", "application/octet-stream")
                    files = {
                        settings.tioj_instance.input_file: dummy_file,
                        settings.tioj_instance.output_file: dummy_file,
                    }
                    tioj.submit_form(
                        endpoint, data=data, deldata=list(files), files=files
                    )
        else:
            helper.throw_status(
                f"Cannot find {basename(name)} on TIOJ problem {problem_id}, uploading..."
            )
            with open_testcase_files(name, settings, problem) as files:
                tioj.submit_form(
                    settings.endpoints.create_testdata % problem_id,
                    data=data,
                    files=files,
                )

    helper.throw_info(
        f"Completed update the testcase of problem [bold]{problem.metadata['code']}[/bold] to TIOJ problem {problem_id}."
    )
