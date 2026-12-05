"""Select the package format and its metadata path once per problem."""

from enum import StrEnum
from os import PathLike
from pathlib import Path

from dynaconf import Dynaconf


class ProblemFormat(StrEnum):
    AUTO = "auto"
    TPS = "tps"
    TMT = "tmt"


def resolve_problem_format(
    directory: str | PathLike[str], settings: Dynaconf, requested: ProblemFormat
) -> tuple[ProblemFormat, Path]:
    directory = Path(directory)
    if requested == ProblemFormat.TMT:
        return requested, directory / settings.path.get("tmt_metadata", "problem.yaml")

    metadata_path = directory / settings.path.metadata
    if requested == ProblemFormat.AUTO and not metadata_path.exists():
        candidate = directory / settings.path.get("tmt_metadata", "problem.yaml")
        if candidate.is_file():
            return ProblemFormat.TMT, candidate

    return ProblemFormat.TPS, metadata_path
