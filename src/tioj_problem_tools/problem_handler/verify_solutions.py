from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import jsonschema
import yaml
from dynaconf import Dynaconf
from jsonschema import validate

import tioj_problem_tools.helper as helper
from tioj_problem_tools.exceptions import TIOJError
from tioj_problem_tools.problem_handler.problem_format import ProblemFormat

if TYPE_CHECKING:
    from tioj_problem_tools.problem_handler.problem import Problem


def verify_solutions(
    problem: Problem,
    settings: Dynaconf,
    *,
    problem_format: ProblemFormat = ProblemFormat.TPS,
) -> None:
    """Read and validate the package's solution declarations."""
    if problem_format == ProblemFormat.TMT:
        verify_tmt_solutions(problem, settings)
        return

    helper.throw_status("Parsing solutions.json...")

    problem.solutions = helper.read_json(problem.full_path(settings.path.solutions))
    schema = helper.read_json(settings.default.solutions_schema)
    try:
        validate(instance=problem.solutions, schema=schema)
    except jsonschema.exceptions.ValidationError as err:
        helper.throw_error(str(err))

    cnt = 0
    problem.model_solution = ""
    for solution in problem.solutions:
        if (
            problem.solutions[solution]["verdict"]
            == settings.default.solution_code_verdict
        ):
            cnt += 1
            problem.model_solution = solution

    if cnt == 0:
        helper.throw_error(
            f"Cannot find a solution code with verdict {settings.default.solution_code_verdict}"
        )
    elif cnt > 1:
        helper.throw_error(
            f"More than one solution codes with verdict {settings.default.solution_code_verdict}"
        )
    else:
        helper.throw_status(
            f"Found {settings.default.solution_code_verdict} [bold]{problem.model_solution}[/bold]"
        )


def verify_tmt_solutions(problem: Problem, settings: Dynaconf) -> None:
    path = Path(problem.full_path(settings.path.get("tmt_verdicts", "verdicts.yaml")))
    problem.solutions = {}
    problem.model_solution = ""
    if not path.exists():
        return

    helper.throw_status(f"Parsing {path.name}...")
    try:
        entries = yaml.safe_load(helper.read_file(path))
    except yaml.YAMLError as exc:
        raise TIOJError(f"{path}: {exc}") from exc
    if not isinstance(entries, list):
        raise TIOJError(f"{path}: expected a list of solution verdicts")

    for index, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict):
            raise TIOJError(f"{path}: entry {index} must be a mapping")
        filename = entry.get("filename")
        verdict = entry.get("verdict")
        if not isinstance(filename, str) or not filename.strip():
            raise TIOJError(f"{path}: entry {index} needs a filename")
        if filename in problem.solutions:
            raise TIOJError(f"{path}: duplicate solution {filename!r}")
        if not isinstance(verdict, (str, list, dict)):
            raise TIOJError(f"{path}: {filename!r} needs a verdict rule")
        problem.solutions[filename] = entry
