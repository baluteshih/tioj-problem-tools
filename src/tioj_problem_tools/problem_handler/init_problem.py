from __future__ import annotations

from os import PathLike

from dynaconf import Dynaconf

import tioj_problem_tools.helper as helper
from tioj_problem_tools.client import TIOJSession
from tioj_problem_tools.problem_handler.create_empty_problem import create_empty_problem
from tioj_problem_tools.problem_handler.problem import Problem, ProblemFormat


def init_problem(
    prob_directory: str | PathLike[str],
    problem_id: str,
    tioj: TIOJSession,
    settings: Dynaconf,
    *,
    problem_format: ProblemFormat = ProblemFormat.AUTO,
) -> tuple[Problem, str]:
    """Validate the problem directory and resolve its target TIOJ problem ID.

    An empty ID uses the package's `tioj_problem_id` metadata when available.
    The value "new" creates a problem. An explicit numeric ID is normalized.
    """
    helper.throw_status(f"Parsing {prob_directory}...")

    problem = Problem(prob_directory, settings, problem_format=problem_format)

    if problem_id == "":
        helper.throw_status("No problem ID supplied. Checking package metadata...")
        if "tioj_problem_id" in problem.metadata:
            problem_id = problem.metadata["tioj_problem_id"]

    if problem_id == "new":
        helper.throw_status("Assigning new problem_id...")
        problem_id = create_empty_problem(tioj, settings)

    if not problem_id.isdigit():
        helper.throw_error("problem_id must be digits")
    problem_id = str(int(problem_id))

    return problem, problem_id
