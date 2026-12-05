"""Shared form fields and file handling for testcase operations."""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from contextlib import ExitStack, contextmanager
from typing import TYPE_CHECKING, Any, BinaryIO

from dynaconf import Dynaconf

from tioj_problem_tools.exceptions import TIOJError

if TYPE_CHECKING:
    from tioj_problem_tools.problem_handler.problem import Problem


def testcase_limits(metadata: Mapping[str, Any], settings: Dynaconf) -> dict[str, str]:
    """Convert normalized limits in seconds and MiB to TIOJ milliseconds and KiB."""
    fields = settings.tioj_instance
    data = {
        fields.time_limit: str(int(float(metadata["time_limit"]) * 1000)),
        fields.vss_limit: str(int(float(metadata["memory_limit"]) * 1024)),
        fields.output_limit: str(int(float(metadata["output_limit"]) * 1024)),
    }
    if "rss_limit" in metadata:
        data[fields.rss_limit] = str(int(float(metadata["rss_limit"]) * 1024))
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
