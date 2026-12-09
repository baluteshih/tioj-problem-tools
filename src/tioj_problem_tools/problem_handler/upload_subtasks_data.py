from __future__ import annotations

from html import unescape
from typing import TYPE_CHECKING

from dynaconf import Dynaconf

import tioj_problem_tools.helper as helper
from tioj_problem_tools.client import TIOJSession
from tioj_problem_tools.exceptions import TIOJError
from tioj_problem_tools.problem_handler.clean_subtasks_data import clean_subtasks_data
from tioj_problem_tools.problem_handler.get_data_idmap import get_data_idmap

if TYPE_CHECKING:
    from tioj_problem_tools.problem_handler.problem import Problem


# Replace the statement content to fit TIOJ's features.
def statement_filter(content: str, problem_id: str, problem: Problem) -> str:
    return content.replace("^", "^ ")


def upload_subtasks_data(
    problem: Problem, problem_id: str, tioj: TIOJSession, settings: Dynaconf
) -> None:
    """Replace the subtask definitions on a TIOJ problem.

    Requires admin permission.
    """
    helper.throw_status(
        f"Uploading the subtasks' data of problem [bold]{problem.metadata['code']}[/bold] to TIOJ problem {problem_id}..."
    )

    fields = settings.tioj_instance
    native = problem.metadata.get("tioj_native_text")
    upstream_form = False
    if native and "[subtasks_attributes]" in fields.subtasks_data_td_list:
        page = tioj.get(settings.endpoints.edit_problem % problem_id)
        upstream_form = "problem[testdata_sets_attributes]" in unescape(page.text)

    def field(key: str) -> str:
        template = fields[f"subtasks_data_{key}"]
        return (
            template.replace("subtasks_attributes", "testdata_sets_attributes")
            if upstream_form
            else template
        )

    data_idmap = get_data_idmap(problem_id, tioj, settings)
    if native:
        missing = (
            set().union(
                *(
                    problem.mapping.tests_map[name]
                    for name in problem.subtasks["subtasks"]
                )
            )
            - data_idmap.keys()
        )
        if missing:
            raise TIOJError(
                f"Cannot map uploaded testcases to TIOJ positions: {', '.join(sorted(missing))}"
            )

    if upstream_form:
        clean_subtasks_data(
            problem_id, tioj, settings, destroy_regex=field("destroy_regex")
        )
    else:
        clean_subtasks_data(problem_id, tioj, settings)
    data = {}

    for sub in problem.subtasks["subtasks"]:
        index = problem.subtasks["subtasks"][sub]["index"]
        constraints = problem.subtasks["subtasks"][sub]["text"]
        if native:
            constraints = helper.restore_tioj_header(
                constraints, problem.metadata, problem_id
            )
        else:
            constraints = statement_filter(constraints, problem_id, problem)
        score = str(problem.subtasks["subtasks"][sub]["score"])
        lists = []
        if sub in problem.mapping.tests_map:
            for test in sorted(list(problem.mapping.tests_map[sub])):
                if test in data_idmap:
                    lists += data_idmap[test]
                else:
                    helper.throw_warning(
                        f"Cannot find testcase {test} on TIOJ problem {problem_id}."
                    )
        data[field("td_list") % index] = helper.compress_id_list(lists)
        data[field("constraints") % index] = constraints
        data[field("score") % index] = score
        data[field("destroy") % index] = "false"

    tioj.submit_form(settings.endpoints.edit_problem % problem_id, data=data)

    helper.throw_info(
        f"Completed upload the subtasks' data of problem [bold]{problem.metadata['code']}[/bold] to TIOJ problem {problem_id}."
    )
