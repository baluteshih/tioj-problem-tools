from __future__ import annotations

import glob
from typing import TYPE_CHECKING

from dynaconf import Dynaconf

import tioj_problem_tools.helper as helper

if TYPE_CHECKING:
    from tioj_problem_tools.problem_handler.problem import Problem


def verify_testdata(problem: Problem, settings: Dynaconf) -> None:
    """Parse and verify testcases of a tps problem and store the file names of them
    in the problem structure.
    """
    helper.throw_status("Parsing testdata...")

    inputs = glob.glob(
        problem.full_path(settings.path.testdata + settings.path.input_suffix)
    )
    outputs = glob.glob(
        problem.full_path(settings.path.testdata + settings.path.output_suffix)
    )

    input_name = set(s[: -len(settings.path.input_suffix)] for s in inputs)
    output_name = set(s[: -len(settings.path.output_suffix)] for s in outputs)

    for testcase in input_name:
        if testcase not in output_name:
            helper.throw_error(
                f"{testcase}{settings.path.input_suffix} does not have a matched output."
            )

    for testcase in output_name:
        if testcase not in input_name:
            helper.throw_error(
                f"{testcase}{settings.path.output_suffix} does not have a matched input."
            )

    problem.testdata = list(input_name)
    problem.testdata.sort()

    if len(problem.testdata) > 0:
        helper.throw_status(f"Found {len(problem.testdata)} testcases.")
    else:
        helper.throw_warning("Didn't find any testdata.")
