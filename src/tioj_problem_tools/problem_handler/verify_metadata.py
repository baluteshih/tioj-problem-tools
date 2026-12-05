from __future__ import annotations

from typing import TYPE_CHECKING

import jsonschema
from dynaconf import Dynaconf
from jsonschema import validate

import tioj_problem_tools.helper as helper

if TYPE_CHECKING:
    from tioj_problem_tools.problem_handler.problem import Problem


def verify_metadata(problem: Problem, settings: Dynaconf) -> None:
    """Parse and verify problem.json of a tps problem and store it in the problem
    structure.
    """
    helper.throw_status("Parsing problem.json...")

    problem.metadata = helper.read_json(problem.full_path(settings.path.metadata))
    validate_metadata(problem, settings)


def validate_metadata(problem: Problem, settings: Dynaconf) -> None:
    schema = helper.read_json(settings.default.metadata_schema)
    try:
        validate(instance=problem.metadata, schema=schema)
    except jsonschema.exceptions.ValidationError as err:
        helper.throw_error(str(err))

    for prop in schema["properties"]:
        if (prop not in problem.metadata) and ("default" in schema["properties"][prop]):
            problem.metadata[prop] = schema["properties"][prop]["default"]

    # Use old special judge by default if no specjudge_type be appointed.
    if problem.metadata["has_checker"] and problem.metadata["specjudge_type"] == "none":
        problem.metadata["specjudge_type"] = "old"
    if problem.metadata["specjudge_type"] != "none":
        helper.throw_status(
            f"Found special judge type: {problem.metadata['specjudge_type']}"
        )

    if problem.metadata["has_grader"]:
        problem.metadata["interlib_type"] = "header"
    if problem.metadata["interlib_type"] != "none":
        helper.throw_status(
            f"Found interactive library type: {problem.metadata['interlib_type']}"
        )

    if problem.metadata["title"] == "":
        helper.throw_warning("Empty title.")
