from __future__ import annotations

from collections.abc import Iterable
from os.path import basename
from typing import TYPE_CHECKING

from dynaconf import Dynaconf

import tioj_problem_tools.helper as helper
from tioj_problem_tools.problem_handler.testdata import verify_testcase_pairs

if TYPE_CHECKING:
    from tioj_problem_tools.problem_handler.problem import Problem


def verify_testdata(
    problem: Problem, settings: Dynaconf, *, expected: Iterable[str] | None = None
) -> None:
    """Verify testcase pairs using the package's explicit list or configured glob."""
    helper.throw_status("Verifying testdata...")
    problem.testdata = verify_testcase_pairs(
        problem,
        pattern=problem.full_path(settings.path.testdata) if expected is None else "",
        expected=expected,
    )

    unknown = problem.metadata.get("testcase_limits", {}).keys() - {
        basename(name) for name in problem.testdata
    }
    if unknown:
        helper.throw_error(
            f"Testcase limits reference missing files: {', '.join(sorted(unknown))}"
        )

    if len(problem.testdata) > 0:
        helper.throw_status(f"Found {len(problem.testdata)} testcases.")
    else:
        helper.throw_warning("Didn't find any testdata.")
