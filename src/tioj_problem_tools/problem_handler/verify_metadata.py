from __future__ import annotations

from typing import TYPE_CHECKING

import jsonschema
from dynaconf import Dynaconf
from jsonschema import validate

import tioj_problem_tools.helper as helper
from tioj_problem_tools.problem_handler.problem_format import (
    ProblemFormat,
    resolve_problem_format,
)
from tioj_problem_tools.problem_handler.read_tmt import read_tmt_metadata

if TYPE_CHECKING:
    from tioj_problem_tools.problem_handler.problem import Problem


def verify_metadata(
    problem: Problem,
    settings: Dynaconf,
    *,
    problem_format: ProblemFormat = ProblemFormat.AUTO,
) -> ProblemFormat:
    """Identify the package and read its normalized upload metadata."""
    problem_format, metadata_path = resolve_problem_format(
        problem.full_path(""), settings, problem_format
    )
    helper.throw_status(f"Reading problem as {problem_format.value.upper()}...")
    helper.throw_status(f"Parsing {metadata_path.name}...")

    if problem_format == ProblemFormat.TMT:
        problem.metadata, problem.input_suffix, problem.output_suffix = (
            read_tmt_metadata(metadata_path, settings)
        )
    else:
        problem.metadata = helper.read_json(metadata_path)
        problem.input_suffix = settings.path.input_suffix
        problem.output_suffix = settings.path.output_suffix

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

    return problem_format
