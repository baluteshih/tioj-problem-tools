import os
from typing import Any

from dynaconf import Dynaconf

from tioj_problem_tools import helper
from tioj_problem_tools.problem_handler.problem_format import ProblemFormat
from tioj_problem_tools.problem_handler.read_tmt import read_tmt_recipe
from tioj_problem_tools.problem_handler.verify_metadata import verify_metadata
from tioj_problem_tools.problem_handler.verify_sample import verify_sample
from tioj_problem_tools.problem_handler.verify_solutions import verify_solutions
from tioj_problem_tools.problem_handler.verify_subtasks import verify_subtasks
from tioj_problem_tools.problem_handler.verify_testdata import verify_testdata
from tioj_problem_tools.tps_parser import MappingVisitor


class Problem:
    """A verified problem directory and its parsed data."""

    metadata: dict[str, Any]
    solutions: dict[str, Any]
    subtasks: dict[str, Any]
    samples: list[str]
    testdata: list[str]
    model_solution: str
    gen_file: list[str]
    mapping: MappingVisitor

    def __init__(
        self,
        prob_directory: str | os.PathLike[str],
        settings: Dynaconf,
        *,
        problem_format: ProblemFormat = ProblemFormat.AUTO,
    ) -> None:
        self.prob_directory = prob_directory

        problem_format = verify_metadata(self, settings, problem_format=problem_format)
        self._read_data(settings, problem_format)

        helper.throw_info(
            f"Verification done! (problem code: [bold]{self.metadata['code']}[/bold])"
        )

    def _read_data(self, settings: Dynaconf, problem_format: ProblemFormat) -> None:
        samples, testdata = None, None
        if problem_format == ProblemFormat.TMT:
            samples, testdata = read_tmt_recipe(self, settings)

        if self.metadata.get("use_public_sample"):
            samples = None
        verify_sample(self, settings, expected=samples)
        verify_solutions(self, settings, problem_format=problem_format)
        if problem_format == ProblemFormat.TPS:
            verify_subtasks(self, settings)
        verify_testdata(self, settings, expected=testdata)

    def full_path(self, path: str) -> str:
        return os.path.join(self.prob_directory, path)
