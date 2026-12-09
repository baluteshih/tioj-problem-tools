"""Read a TIOJ problem and write a generated TPS or TMT package."""

import json
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fnmatch import fnmatchcase
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml
from dynaconf import Dynaconf

from tioj_problem_tools.client import TIOJSession
from tioj_problem_tools.exceptions import TIOJError
from tioj_problem_tools.problem_handler.edit_problem import metadata_form_fields
from tioj_problem_tools.problem_handler.problem_format import ProblemFormat


@dataclass
class Subtask:
    positions: set[int]
    score: Decimal
    text: str


@dataclass
class Package:
    title: str
    statements: dict[str, str]
    samples: list[tuple[str, str]]
    testcase_ids: list[int]
    limits: list[dict[str, int | None]]
    subtasks: list[Subtask]
    checker: str
    score_precision: int
    judge: dict
    checker_source: str
    header_source: str
    grader_source: str


LIMIT_FIELDS = ("time_limit", "vss_limit", "rss_limit", "output_limit")


def read_problem(tioj: TIOJSession, settings: Dynaconf, problem_id: str) -> Package:
    endpoint = settings.endpoints.get("problem_json", "problems/%s.json") % problem_id
    form, _ = tioj.get_form(settings.endpoints.edit_problem % problem_id)
    fields = settings.tioj_instance
    mapping = metadata_form_fields(settings)

    def field(key: str, default: str) -> str:
        return str(form.get(mapping.get(key), default))

    if mapping["title"] not in form:
        raise TIOJError("Could not read the TIOJ problem edit form")
    checker = field("default_scoring_args", "")
    specjudge = field("specjudge_type", "none")
    interlib = field("interlib_type", "none")
    if specjudge not in ("none", "old", "new"):
        raise TIOJError(f"Unsupported TIOJ special judge type: {specjudge!r}")
    if interlib not in ("none", "header"):
        raise TIOJError(f"Unsupported TIOJ interactive library type: {interlib!r}")

    def boolean(key: str) -> int:
        value = field(key, "0").lower()
        if value in ("0", "false", ""):
            return 0
        if value in ("1", "true", "on"):
            return 1
        raise ValueError(f"invalid {key}: {value!r}")

    checker_source = str(form.get(fields.checker, ""))
    header_source = str(form.get(fields.header, ""))
    grader_source = str(form.get(fields.grader, ""))
    if specjudge != "none" and not checker_source.strip():
        raise TIOJError("The TIOJ edit form is missing special judge source")
    if interlib == "header" and not {fields.header, fields.grader} <= form.keys():
        raise TIOJError("The TIOJ edit form is missing interactive library source")

    try:
        raw = tioj.get(endpoint).json(parse_float=Decimal)
        if str(raw["id"]) != problem_id:
            raise ValueError("problem ID does not match")
        cases = sorted(raw["testdata"], key=lambda row: row["position"])
        if not cases:
            raise ValueError("the problem has no formal testcases")
        if [case["position"] for case in cases] != list(range(len(cases))):
            raise ValueError("testcase positions are not contiguous")
        ids = [int(case["id"]) for case in cases]
        if len(set(ids)) != len(ids) or any(case_id <= 0 for case_id in ids):
            raise ValueError("invalid or duplicate testcase IDs")
        limits = [{key: case[key] for key in LIMIT_FIELDS} for case in cases]
        for limits_row in limits:
            for key, value in limits_row.items():
                if value is None and key in ("vss_limit", "rss_limit"):
                    continue
                if type(value) is not int or value < 0:
                    raise ValueError(f"invalid testcase {key}")
            if all(limits_row[key] is None for key in ("vss_limit", "rss_limit")):
                raise ValueError("missing testcase memory limits")
        stages = int(field("num_processes", "1"))
        if not 1 <= stages <= 10:
            raise ValueError("invalid execution stage count")
        raw_compilers = form.get(mapping["banned_compiler_ids"]) or []
        if not isinstance(raw_compilers, list):
            raw_compilers = [raw_compilers]
        compiler_ids = [int(value) for value in raw_compilers]
        if any(value <= 0 for value in compiler_ids):
            raise ValueError("invalid banned compiler ID")
        ignore_list = field("verdict_ignore_td_list", "").strip()
        if ignore_list:
            parse_positions(ignore_list, len(cases))
        judge = {
            "specjudge_type": specjudge,
            "interlib_type": interlib,
            "has_checker": specjudge != "none",
            "has_grader": interlib == "header",
            "num_processes": stages,
            "judge_between_stages": boolean("judge_between_stages"),
            "strict_mode": boolean("strict_mode"),
            "verdict_ignore_td_list": ignore_list,
            "banned_compiler_ids": compiler_ids,
        }
        if specjudge != "none":
            compiler_id = int(field("specjudge_compiler_id", ""))
            if compiler_id <= 0:
                raise ValueError("invalid special judge compiler ID")
            judge["specjudge_compiler_id"] = compiler_id
        groups = []
        for group in sorted(raw["testdata_sets"], key=lambda item: item["id"]):
            positions = parse_positions(group["td_list"], len(cases))
            score = Decimal(str(group["score"]))
            if not score.is_finite() or score < 0:
                raise ValueError("invalid subtask score")
            groups.append(Subtask(positions, score, group.get("constraints") or ""))
        precision = int(field("score_precision", "2"))
        if not 0 <= precision <= 6:
            raise ValueError("invalid score precision")
    except (AttributeError, KeyError, TypeError, ValueError, InvalidOperation) as exc:
        raise TIOJError(f"Cannot convert problem {problem_id}: {exc}") from exc

    return Package(
        title=field("title", ""),
        statements={
            key: str(form.get(form_field, ""))
            for key, form_field in fields.auto_upload.items()
        },
        samples=read_samples(form, fields.sample_input, fields.sample_output),
        testcase_ids=ids,
        limits=limits,
        subtasks=groups,
        checker=checker,
        score_precision=precision,
        judge=judge,
        checker_source=checker_source,
        header_source=header_source,
        grader_source=grader_source,
    )


def read_samples(
    form: dict, input_field: str, output_field: str
) -> list[tuple[str, str]]:
    pattern = re.compile(re.escape(input_field).replace("%d", r"([0-9]+)"))
    samples = {}
    for key, value in form.items():
        match = pattern.fullmatch(key)
        if not match:
            continue
        index = int(match[1])
        output_key = output_field % index
        if output_key not in form:
            raise TIOJError(f"Sample {index} has no output field")
        answer = form[output_key]
        id_key = key.rsplit("[", 1)[0] + "[id]"
        if value or answer or form.get(id_key):
            samples[index] = (str(value or ""), str(answer or ""))
    return [samples[index] for index in sorted(samples)]


def parse_positions(value: str, count: int) -> set[int]:
    positions: set[int] = set()
    for part in value.split(","):
        match = re.fullmatch(r"([0-9]+)(?:-([0-9]+))?", part.strip())
        if not match:
            raise ValueError(f"unsupported subtask testcase range {part!r}")
        first, last = int(match[1]), int(match[2] or match[1])
        if not 0 <= first <= last < count:
            raise ValueError(
                f"subtask testcase range outside available positions: {part!r}"
            )
        positions.update(range(first, last + 1))
    return positions


def relative_path(value: str) -> Path:
    path = Path(value)
    if path.is_absolute() or ".." in path.parts or not path.name:
        raise TIOJError(
            f"Download requires a relative path inside the package: {value!r}"
        )
    return path


def output_stem(pattern: str, name: str) -> Path:
    path = relative_path(pattern)
    if any(char in str(path.parent) for char in "*?[]"):
        raise TIOJError(f"Download requires a fixed directory in glob {pattern!r}")
    if fnmatchcase(name, path.name):
        return path.parent / name
    if path.name.count("*") != 1 or any(char in path.name for char in "?[]"):
        raise TIOJError(f"Cannot generate a filename for glob {pattern!r}")
    return path.parent / path.name.replace("*", name)


def write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as file:
        file.write(data)


def write_text(path: Path, value: str) -> None:
    write_bytes(path, value.encode())


def testcase_suffixes(settings: Dynaconf) -> tuple[str, str]:
    suffixes = settings.path.input_suffix, settings.path.output_suffix
    if suffixes[0] == suffixes[1] or any(
        not isinstance(suffix, str) or not re.fullmatch(r"\.[\w.-]+", suffix)
        for suffix in suffixes
    ):
        raise TIOJError("Download requires distinct, valid input and output suffixes")
    return suffixes


def write_package(
    path: Path,
    package: Package,
    problem_id: str,
    fmt: ProblemFormat,
    settings: Dynaconf,
    suffixes: tuple[str, str],
) -> list[tuple[Path, str]]:
    tmt = fmt == ProblemFormat.TMT
    time, vss, rss, output = (package.limits[0][key] or 0 for key in LIMIT_FIELDS)
    code = f"tioj-{problem_id}"
    paths = settings.path
    input_suffix, output_suffix = suffixes
    cases = [f"case{index:08}" for index in range(len(package.testcase_ids))]
    layout = []
    width = len(str(len(cases)))
    for index, name in enumerate(cases, 1):
        if tmt:
            stem = (
                relative_path(paths.get("tmt_testcases", "testcases"))
                / f"{index:0{width}}-{name}-1"
            )
        else:
            stem = output_stem(paths.testdata, f"{name}-01")
            if not stem.name.endswith("-01") or "." in stem.name:
                raise TIOJError(
                    f"TPS testcase glob {paths.testdata!r} must allow stems ending in -01 without dots"
                )
            name = stem.name.removesuffix("-01")
            if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
                raise TIOJError(
                    f"TPS testcase glob {paths.testdata!r} produces an invalid testset name"
                )
        layout.append((stem, name))
    cases = [name for _, name in layout]

    shared = {
        "use_public_sample": True,
        "tioj_native_text": True,
        "score_precision": package.score_precision,
    }
    if tmt:
        judge = package.judge
        if (
            judge["has_checker"]
            or judge["has_grader"]
            or judge["num_processes"] != 1
            or judge["judge_between_stages"]
            or judge["strict_mode"]
            or judge["verdict_ignore_td_list"]
            or judge["banned_compiler_ids"]
        ):
            raise TIOJError(
                "TMT download supports ordinary batch problems without special judge settings"
            )
        if any(
            tuple(row[key] or 0 for key in LIMIT_FIELDS) != (time, vss, rss, output)
            for row in package.limits[1:]
        ):
            raise TIOJError("TMT cannot represent differing per-testcase limits")
        if package.checker.strip() != "white-diff":
            raise TIOJError("TMT CMS requires TIOJ's white-diff checker settings")
        if vss or not rss or rss % 1024 or not output or output % 1024 or not time:
            raise TIOJError("TIOJ limits cannot be represented in TMT CMS")
        if any(
            group.score != group.score.to_integral_value()
            or "\n" in group.text
            or "\r" in group.text
            or " ".join(group.text.split()) != group.text
            for group in package.subtasks
        ):
            raise TIOJError(
                "TMT requires integral subtask scores and single-line descriptions"
            )
        covered = set().union(*(group.positions for group in package.subtasks))
        if covered != set(range(len(package.testcase_ids))):
            raise TIOJError("TMT requires every testcase to belong to a subtask")
        config = {
            "title": package.title,
            "short_name": code,
            "judge_convention": "cms",
            "problem_type": "batch",
            "tmt_version": "0.1.0",
            "input_extension": input_suffix,
            "output_extension": output_suffix,
            "validator": {"type": "default"},
            "checker": {"type": "default"},
            "answer_generation": {"type": "solution", "filename": "model.py"},
            "solution": {
                "type": "default",
                "time_limit": f"{time} ms",
                "memory_limit": f"{rss // 1024} MiB",
                "output_limit": f"{output // 1024} MiB",
            },
            "extra": {"tioj_problem_tools": shared},
        }
        write_text(
            path / relative_path(paths.get("tmt_metadata", "problem.yaml")),
            yaml.safe_dump(config, sort_keys=False),
        )
    else:
        write_json(
            path / relative_path(paths.metadata),
            {
                **shared,
                **package.judge,
                "tioj_source_problem_id": problem_id,
                "testcase_limits": {
                    stem.name: limits
                    for (stem, _), limits in zip(layout, package.limits, strict=True)
                },
                "code": code,
                "title": package.title,
                "type": "Batch",
                "time_limit": time / 1000,
                "memory_limit": vss / 1024,
                "rss_limit": rss / 1024,
                "output_limit": output / 1024,
                "default_scoring_args": package.checker,
            },
        )

    if not tmt and package.judge["has_checker"]:
        write_text(path / relative_path(paths.checker), package.checker_source)
    if not tmt and package.judge["has_grader"]:
        write_text(path / relative_path(paths.header % code), package.header_source)
        write_text(path / relative_path(paths.grader), package.grader_source)

    for field, statement_path in paths.auto_upload.items():
        if field in package.statements:
            write_text(path / relative_path(statement_path), package.statements[field])
    for index, (data, answer) in enumerate(package.samples):
        sample = path / output_stem(paths.public_sample, f"{index:08}")
        write_text(Path(str(sample) + input_suffix), data)
        write_text(Path(str(sample) + output_suffix), answer)

    recipe = []
    for name in cases:
        manual = f"manual {name}{input_suffix}"
        if tmt:
            manual += f" {name}{output_suffix}"
        recipe.extend((f"@testset {name}", manual, ""))
    subtasks = {}
    for index, group in enumerate(package.subtasks):
        name = f"subtask{index:04}"
        recipe.append(f"@subtask {name}" + (f" {int(group.score)}" if tmt else ""))
        if tmt and group.text:
            recipe.append(f"@description {group.text}")
        recipe.extend(f"@include {cases[pos]}" for pos in sorted(group.positions))
        recipe.append("")
        subtasks[name] = {
            "index": index,
            "score": float(group.score),
            "text": group.text,
        }

    if tmt:
        write_text(path / "compiler.yaml", "{}\n")
        recipe_path = paths.get("tmt_recipe", "recipe")
    else:
        recipe_path = paths.gen_file
        write_json(path / relative_path(paths.subtasks), {"subtasks": subtasks})
    write_text(path / relative_path(recipe_path), "\n".join(recipe))
    return layout


def write_json(path: Path, value: dict) -> None:
    write_text(path, json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def download_problem(
    tioj: TIOJSession,
    settings: Dynaconf,
    problem_id: str,
    directory: Path,
    fmt: ProblemFormat,
) -> None:
    if not re.fullmatch(r"[1-9][0-9]*", problem_id):
        raise TIOJError("Problem ID must be a positive integer")
    if fmt not in (ProblemFormat.TPS, ProblemFormat.TMT):
        raise TIOJError("Choose --format tps or --format tmt")
    if directory.exists() or directory.is_symlink():
        raise TIOJError(f"Destination already exists: {directory}")
    package = read_problem(tioj, settings, problem_id)
    try:
        with TemporaryDirectory(dir=directory.parent, prefix=".tioj-download-") as temp:
            staged = Path(temp) / "package"
            staged.mkdir(mode=0o700)
            suffixes = testcase_suffixes(settings)
            layout = write_package(staged, package, problem_id, fmt, settings, suffixes)
            endpoint = settings.endpoints.get(
                "download_testdata", "testdata/%s?type=%s"
            )
            manuals = (
                Path("generator/manual")
                if fmt == ProblemFormat.TMT
                else relative_path(settings.path.gen_file).parent / "manual"
            )
            for case_id, (stem, name) in zip(package.testcase_ids, layout, strict=True):
                for kind, suffix in zip(("input", "output"), suffixes, strict=True):
                    response = tioj.get(endpoint % (case_id, kind))
                    if (
                        "attachment"
                        not in response.headers.get("Content-Disposition", "").lower()
                    ):
                        raise TIOJError(
                            f"Expected a testcase attachment for case {case_id} ({kind})"
                        )
                    write_bytes(staged / (str(stem) + suffix), response.content)
                    if fmt == ProblemFormat.TMT or kind == "input":
                        write_bytes(
                            staged / manuals / (name + suffix), response.content
                        )
            staged.rename(directory)
    except OSError as exc:
        raise TIOJError(f"Cannot write download to {directory}: {exc}") from exc
