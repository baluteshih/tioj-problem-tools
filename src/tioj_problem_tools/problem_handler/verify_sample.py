from __future__ import annotations

from collections.abc import Iterable
from os.path import basename
from typing import TYPE_CHECKING

from dynaconf import Dynaconf

import tioj_problem_tools.helper as helper
from tioj_problem_tools.problem_handler.testdata import verify_testcase_pairs

if TYPE_CHECKING:
    from tioj_problem_tools.problem_handler.problem import Problem


def verify_sample(
    problem: Problem, settings: Dynaconf, *, expected: Iterable[str] | None = None
) -> None:
    """Verify sample pairs using the package's explicit list or configured glob."""
    helper.throw_status("Verifying sample testcases...")

    if expected is None:
        use_public_sample = problem.metadata.get(
            "use_public_sample", problem.metadata.get("has_grader", False)
        )
        sample_path = (
            settings.path.public_sample if use_public_sample else settings.path.sample
        )
        problem.samples = verify_testcase_pairs(
            problem, pattern=problem.full_path(sample_path)
        )
    else:
        problem.samples = verify_testcase_pairs(problem, expected=expected)

    if len(problem.samples) > 0:
        helper.throw_status(
            "Found sample: " + ", ".join([basename(s) for s in problem.samples])
        )
    else:
        helper.throw_warning("Didn't find any sample.")
