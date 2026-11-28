import re

import src.helper as helper

"""
Requirement: Admin permission.

Description: Remove all the subtasks' data of a TIOJ problem. 

Return value: None
"""


def clean_subtasks_data(problem_id, tioj, settings):
    helper.throw_status(f"Cleaning the subtasks' data of TIOJ problem {problem_id}...")

    data = {}

    form_data, submit_endpoint = tioj.get_form(
        settings.endpoints.edit_problem % problem_id
    )

    for column in form_data:
        if (
            re.match(settings.tioj_instance.subtasks_data_destroy_regex, column)
            is not None
        ):
            data[column] = 1

    tioj.submit_form(settings.endpoints.edit_problem % problem_id, data=data)
