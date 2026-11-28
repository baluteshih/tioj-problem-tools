from __future__ import annotations

from dynaconf import Dynaconf

import tioj_problem_tools.helper as helper
from tioj_problem_tools.client import TIOJSession


def create_empty_problem(tioj: TIOJSession, settings: Dynaconf) -> str:
    """Create an empty problem on TIOJ, invisible by default.

    Returns: The created problem id.

    Requires admin permission.
    """
    helper.throw_status("Creating empty problem...")
    response = tioj.submit_form(
        settings.endpoints.create_problem, data={"problem[visible_state]": "invisible"}
    )
    problem_id = response.url.split("/")[-1]
    helper.throw_info(f"Successfully create an empty problem! (id: {problem_id})")
    return problem_id
