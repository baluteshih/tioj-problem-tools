from __future__ import annotations

import re
from os.path import isfile
from typing import TYPE_CHECKING, Any

from dynaconf import Dynaconf

import tioj_problem_tools.helper as helper
from tioj_problem_tools.client import TIOJSession

if TYPE_CHECKING:
    from tioj_problem_tools.problem_handler.problem import Problem


# Replace the statement content to fit TIOJ's features.
def statement_filter(content: str, problem_id: str, problem: Problem, path: str) -> str:
    if re.match(r".*\.md$", path):
        content = content.replace("^", "^ ")
    content = content.replace(
        problem.metadata["code"] + ".h", "lib%04d.h" % int(problem_id)
    )
    return content


# Add a statement file into the form's data. A missing file is left out of the form, which leaves
# whatever TIOJ already holds in that field alone; with clear_missing it is uploaded as an empty
# string instead, so the problem directory determines all statement fields.
def add_statement(
    data: dict[str, Any],
    name: str,
    path: str,
    found_msg: str,
    problem_id: str,
    problem: Problem,
    clear_missing: bool,
) -> None:
    if isfile(path):
        helper.throw_status(found_msg)
        content = helper.read_file(path)
        data[name] = (
            helper.restore_tioj_header(content, problem.metadata, problem_id)
            if problem.metadata.get("tioj_native_text")
            else statement_filter(content, problem_id, problem, path)
        )
    elif clear_missing:
        helper.throw_warning(
            f"Cannot find {path}, clearing the corresponding field on TIOJ."
        )
        data[name] = ""


def metadata_form_fields(settings: Dynaconf) -> dict[str, str]:
    """Return TIOJ metadata mappings, including defaults for existing configs."""
    return {
        "title": "problem[name]",
        "default_scoring_args": "problem[default_scoring_args]",
        "score_precision": "problem[score_precision]",
        "banned_compiler_ids": "problem[compiler_ids][]",
        **settings.tioj_instance.auto_parse,
    }


def edit_problem(
    problem: Problem,
    problem_id: str,
    tioj: TIOJSession,
    settings: Dynaconf,
    clear_missing_statements: bool = False,
) -> None:
    """Parse problem.json and the statements. Upload them to a TIOJ problem.

    Returns: None

    Requires admin permission.
    """
    helper.throw_status(
        f"Editing the metadata of problem [bold]{problem.metadata['code']}[/bold] on TIOJ problem {problem_id}..."
    )

    data = {}

    for prop in settings.tioj_instance.auto_upload:
        if prop in settings.path.auto_upload:
            add_statement(
                data,
                settings.tioj_instance.auto_upload[prop],
                problem.full_path(settings.path.auto_upload[prop]),
                f"Found {prop}!",
                problem_id,
                problem,
                clear_missing_statements,
            )
        else:
            helper.throw_warning(
                f"Cannot match {prop} from tioj_instance.auto_upload with path.auto_upload."
            )

    for prop, field in metadata_form_fields(settings).items():
        if prop in problem.metadata:
            data[field] = problem.metadata[prop]

    tioj.submit_form(settings.endpoints.edit_problem % problem_id, data=data)

    helper.throw_info(
        f"Completed edit the metadata of problem [bold]{problem.metadata['code']}[/bold] on TIOJ problem {problem_id}."
    )
