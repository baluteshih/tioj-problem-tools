"""Read a generated CMS batch package in TMT's native layout."""

from __future__ import annotations

import json
import math
import re
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING, Any

import jsonschema
import yaml
from dynaconf import Dynaconf

from tioj_problem_tools import helper
from tioj_problem_tools.exceptions import TIOJError
from tioj_problem_tools.tmt_recipe import parse_recipe
from tioj_problem_tools.tps_parser import MappingVisitor

if TYPE_CHECKING:
    from tioj_problem_tools.problem_handler.problem import Problem


def read_tmt_yaml(path: Path, settings: Dynaconf, schema_name: str) -> Any:
    """Read a TMT YAML document using the configured or bundled JSON Schema."""
    local_schema = f"{{CONFIGS_DIR}}/{schema_name}.schema"
    schema_path = settings.default.get(f"{schema_name}_schema")
    if not schema_path:
        schema_path = (
            local_schema
            if Path(helper.expand_settings_variable(local_schema)).exists()
            else f"{{RESOURCES_DIR}}/configs.example/{schema_name}.schema"
        )
    try:
        schema = json.loads(helper.read_file(schema_path))
    except ValueError as exc:
        raise TIOJError(f"{schema_path}: invalid JSON Schema: {exc}") from exc

    try:
        config = yaml.safe_load(helper.read_file(path))
        jsonschema.validate(config, schema)
        return config
    except jsonschema.SchemaError as exc:
        raise TIOJError(f"{schema_path}: invalid JSON Schema: {exc.message}") from exc
    except jsonschema.ValidationError as exc:
        field = ".".join(map(str, exc.absolute_path)) or "root"
        raise TIOJError(f"{path}: {field}: {exc.message}") from exc
    except yaml.YAMLError as exc:
        raise TIOJError(f"{path}: {exc}") from exc


def read_tmt_metadata(path: Path, settings: Dynaconf) -> tuple[dict, str, str]:
    config = read_tmt_yaml(path, settings, "tmt_metadata")
    try:
        if not isinstance(config, dict) or (
            config.get("judge_convention"),
            config.get("problem_type"),
        ) != ("cms", "batch"):
            raise ValueError("expected a TMT CMS batch problem")
        solution = config["solution"]
        if solution["type"] != "default":
            raise ValueError("only standalone solutions are supported")
        checker = config.get("checker", {"type": "default"})
        if (
            not isinstance(checker, dict)
            or checker.get("type") != "default"
            or checker.get("arguments")
        ):
            raise ValueError("expected the default CMS checker without arguments")

        time = limit(solution["time_limit"], {"s": 1, "ms": 0.001})
        units = {"M": 1, "MiB": 1, "G": 1024, "GiB": 1024}
        output = solution["output_limit"]
        metadata = {
            "code": config["short_name"],
            "title": config["title"],
            "type": "Batch",
            "default_scoring_args": "white-diff",
            "time_limit": time,
            "memory_limit": 0,
            "rss_limit": limit(solution["memory_limit"], units),
            "output_limit": (
                limit(settings.path.get("tmt_unlimited_output_limit", "1 GiB"), units)
                if output == "unlimited"
                else limit(output, units)
            ),
        }
        extra = config.get("extra")
        tools = extra.get("tioj_problem_tools") if isinstance(extra, dict) else None
        if isinstance(tools, dict):
            for key in ("use_public_sample", "tioj_native_text"):
                if type(tools.get(key)) is bool:
                    metadata[key] = tools[key]
            precision = tools.get("score_precision")
            if type(precision) is int and 0 <= precision <= 6:
                metadata["score_precision"] = precision
        suffixes = config["input_extension"], config["output_extension"]
        if suffixes[0] == suffixes[1] or any(
            not isinstance(suffix, str) or not re.fullmatch(r"\.[\w.-]+", suffix)
            for suffix in suffixes
        ):
            raise ValueError("expected distinct input and output file extensions")
        return metadata, *suffixes
    except (KeyError, TypeError, ValueError) as exc:
        raise TIOJError(f"{path}: {exc}") from exc


def limit(value: str, units: dict[str, float]) -> float:
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s+(\w+)", str(value).strip())
    if match and match[2] in units:
        number = float(Decimal(match[1]) * Decimal(str(units[match[2]])))
        if math.isfinite(number) and number > 0:
            return number
    raise ValueError(f"invalid resource limit {value!r}")


def read_tmt_recipe(
    problem: Problem, settings: Dynaconf
) -> tuple[list[str], list[str]]:
    """Read subtask data and return the expected sample and testcase paths."""
    recipe = problem.full_path(settings.path.get("tmt_recipe", "recipe"))
    try:
        groups = parse_recipe(helper.read_file(recipe))
    except ValueError as exc:
        raise TIOJError(f"{recipe}: {exc}") from exc

    # TMT gives indices to every testset, but skips include-only subtasks.
    indexed = [
        name for name, group in groups.items() if group.score is None or group.count
    ]
    width = len(str(len(indexed)))
    own = {
        name: groups[name].names(index, width, name)
        for index, name in enumerate(indexed, 1)
    }
    all_tests = set().union(*own.values())
    if not all_tests:
        raise TIOJError("TMT recipe has no testcases")

    mapping = MappingVisitor()
    subtasks = {}
    for name, group in groups.items():
        members = set(own.get(name, ()))
        for dependency in group.includes:
            members.update(mapping.tests_map[dependency])
        mapping.tests_map[name] = members
        if group.score is not None:
            if not members:
                raise TIOJError(f"TMT subtask {name!r} has no testcases")
            subtasks[name] = {
                "index": len(subtasks),
                "score": group.score,
                "text": group.text,
            }
    if not subtasks or all_tests != set().union(
        *(mapping.tests_map[name] for name in subtasks)
    ):
        raise TIOJError("TMT CMS testcases must all belong to declared subtasks")

    directory = Path(problem.full_path(settings.path.get("tmt_testcases", "testcases")))
    samples = set()
    for name in ("sample", "samples"):
        if name in groups and groups[name].score in (None, 0):
            samples.update(mapping.tests_map[name])
    problem.subtasks = {"subtasks": subtasks}
    problem.mapping = mapping
    return [str(directory / name) for name in samples], [
        str(directory / name) for name in all_tests
    ]
