import os
from enum import StrEnum
from pathlib import Path
from typing import Any

from dynaconf import Dynaconf

from tioj_problem_tools import helper
from tioj_problem_tools.problem_handler.read_tmt import read_metadata, read_testcases
from tioj_problem_tools.problem_handler.verify_metadata import (
    validate_metadata,
    verify_metadata,
)
from tioj_problem_tools.problem_handler.verify_sample import verify_sample
from tioj_problem_tools.problem_handler.verify_solutions import verify_solutions
from tioj_problem_tools.problem_handler.verify_subtasks import verify_subtasks
from tioj_problem_tools.problem_handler.verify_testdata import verify_testdata
from tioj_problem_tools.tps_parser import MappingVisitor


class ProblemFormat(StrEnum):
    AUTO = "auto"
    TPS = "tps"
    TMT = "tmt"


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

        self.input_suffix = settings.path.input_suffix
        self.output_suffix = settings.path.output_suffix
        tmt_metadata = Path(
            self.full_path(settings.path.get("tmt_metadata", "problem.yaml"))
        )
        if problem_format == ProblemFormat.AUTO:
            tps_metadata = Path(self.full_path(settings.path.metadata))
            problem_format = (
                ProblemFormat.TMT
                if not tps_metadata.exists() and tmt_metadata.is_file()
                else ProblemFormat.TPS
            )
        helper.throw_status(f"Reading problem as {problem_format.value.upper()}...")
        if problem_format == ProblemFormat.TMT:
            self.metadata, self.input_suffix, self.output_suffix = read_metadata(
                tmt_metadata, settings
            )
            validate_metadata(self, settings)
            read_testcases(self, settings)
        else:
            verify_metadata(self, settings)
            verify_sample(self, settings)
            verify_solutions(self, settings)
            verify_subtasks(self, settings)
            verify_testdata(self, settings)

        helper.throw_info(
            f"Verification done! (problem code: [bold]{self.metadata['code']}[/bold])"
        )

    def full_path(self, path: str) -> str:
        return os.path.join(self.prob_directory, path)
