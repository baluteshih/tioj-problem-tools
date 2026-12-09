"""Shared form fields and file handling for testcase operations."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from contextlib import ExitStack, contextmanager
from decimal import Decimal
from glob import glob
from os.path import basename
from pathlib import Path
from typing import TYPE_CHECKING, Any, BinaryIO

from dynaconf import Dynaconf

from tioj_problem_tools.exceptions import TIOJError

if TYPE_CHECKING:
    from tioj_problem_tools.problem_handler.problem import Problem


def verify_testcase_pairs(
    problem: Problem, *, pattern: str = "", expected: Iterable[str] | None = None
) -> list[str]:
    """Verify both files for every discovered or explicitly expected testcase."""
    suffixes = problem.input_suffix, problem.output_suffix
    if expected is None:
        expected = {
            path.removesuffix(suffix)
            for suffix in suffixes
            for path in glob(pattern + suffix)
        }
    stems = sorted(expected)
    for stem in stems:
        for suffix in suffixes:
            file = Path(stem + suffix)
            if not file.is_file():
                raise TIOJError(f"Missing testcase file: {file}")
    return stems


def testcase_limits(
    metadata: Mapping[str, Any], settings: Dynaconf, name: str = ""
) -> dict[str, str]:
    """Convert normalized limits in seconds and MiB to TIOJ milliseconds and KiB."""
    fields = settings.tioj_instance
    overrides = metadata.get("testcase_limits", {})
    if basename(name) in overrides:
        return {
            fields[key]: "" if value is None else str(value)
            for key, value in overrides[basename(name)].items()
        }
    data = {
        fields.time_limit: str(int(Decimal(str(metadata["time_limit"])) * 1000)),
        fields.vss_limit: str(int(Decimal(str(metadata["memory_limit"])) * 1024)),
        fields.output_limit: str(int(Decimal(str(metadata["output_limit"])) * 1024)),
    }
    if "rss_limit" in metadata:
        data[fields.rss_limit] = str(int(Decimal(str(metadata["rss_limit"])) * 1024))
    return data


@contextmanager
def open_testcase_files(
    name: str, settings: Dynaconf, problem: Problem
) -> Iterator[dict[str, BinaryIO]]:
    """Open a fresh pair of files for one form submission and always close them."""
    with ExitStack() as stack:
        try:
            files = {
                settings.tioj_instance.input_file: stack.enter_context(
                    open(name + problem.input_suffix, "rb")
                ),
                settings.tioj_instance.output_file: stack.enter_context(
                    open(name + problem.output_suffix, "rb")
                ),
            }
        except OSError as exc:
            raise TIOJError(f"Cannot open testcase {name}: {exc}") from exc
        yield files
