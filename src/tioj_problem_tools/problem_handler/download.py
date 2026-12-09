"""Read a TIOJ batch problem and write a generated TPS or TMT package."""

import json
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml
from dynaconf import Dynaconf

from tioj_problem_tools.client import TIOJSession
from tioj_problem_tools.exceptions import TIOJError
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
    limits: tuple[int, int, int, int]
    subtasks: list[Subtask]
    checker: str
    score_precision: int


LIMIT_FIELDS = ("time_limit", "vss_limit", "rss_limit", "output_limit")


def read_problem(tioj: TIOJSession, settings: Dynaconf, problem_id: str) -> Package:
    endpoint = settings.endpoints.get("problem_json", "problems/%s.json") % problem_id
    form, _ = tioj.get_form(settings.endpoints.edit_problem % problem_id)
    fields = settings.tioj_instance
    mapping = fields.auto_parse

    def field(key: str, default: str) -> str:
        return str(form.get(mapping.get(key, f"problem[{key}]"), default))

    if mapping.get("title", "problem[name]") not in form:
        raise TIOJError("Could not read the TIOJ problem edit form")
    if (
        field("specjudge_type", "none") != "none"
        or field("interlib_type", "none") != "none"
        or field("num_processes", "1") != "1"
        or field("judge_between_stages", "0") not in ("0", "false", "")
        or field("strict_mode", "0") not in ("0", "false", "")
        or field("verdict_ignore_td_list", "").strip()
        or form.get("problem[compiler_ids][]")
    ):
        raise TIOJError(
            "Download supports ordinary batch problems without special judge settings"
        )
    checker = field("default_scoring_args", "").strip()
    if checker not in ("", "line", "white-diff", "strict"):
        raise TIOJError(f"Unsupported TIOJ checker settings: {checker!r}")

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
        limits = {
            tuple(
                0
                if key in ("vss_limit", "rss_limit") and case[key] is None
                else case[key]
                for key in LIMIT_FIELDS
            )
            for case in cases
        }
        if len(limits) != 1:
            raise ValueError("per-testcase limits differ")
        (limit,) = limits
        if any(type(value) is not int or value < 0 for value in limit):
            raise ValueError("invalid testcase limits")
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
            key: str(form.get(fields.auto_upload.get(key, ""), ""))
            for key in ("description", "input", "output", "hints", "source")
        },
        samples=read_samples(form, fields.sample_input, fields.sample_output),
        testcase_ids=ids,
        limits=limit,
        subtasks=groups,
        checker=checker,
        score_precision=precision,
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


def write_package(
    path: Path, package: Package, problem_id: str, fmt: ProblemFormat
) -> list[str]:
    tmt = fmt == ProblemFormat.TMT
    time, vss, rss, output = package.limits
    code = f"tioj-{problem_id}"
    shared = {
        "use_public_sample": True,
        "tioj_native_text": True,
        "score_precision": package.score_precision,
    }
    if tmt:
        if package.checker != "white-diff":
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
            "input_extension": ".in",
            "output_extension": ".out",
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
        (path / "problem.yaml").write_text(
            yaml.safe_dump(config, sort_keys=False), encoding="utf-8"
        )
    else:
        write_json(
            path / "problem.json",
            {
                **shared,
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

    (path / "statement").mkdir()
    for field, content in package.statements.items():
        (path / "statement" / f"{field}.md").write_bytes(content.encode())
    if package.samples:
        samples = path / "public/examples"
        samples.mkdir(parents=True)
        for index, (data, answer) in enumerate(package.samples):
            (samples / f"{index:08}.in").write_bytes(data.encode())
            (samples / f"{index:08}.out").write_bytes(answer.encode())

    cases = [f"case{index:08}" for index in range(len(package.testcase_ids))]
    recipe = []
    stems = []
    width = len(str(len(cases)))
    for index, name in enumerate(cases, 1):
        manual = f"manual {name}.in {name}.out" if tmt else f"manual {name}.in"
        recipe.extend((f"@testset {name}", manual, ""))
        stems.append(f"{index:0{width}}-{name}-1" if tmt else f"{name}-01")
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
        (path / "compiler.yaml").write_text("{}\n", encoding="utf-8")
        (path / "recipe").write_text("\n".join(recipe), encoding="utf-8")
    else:
        (path / "gen").mkdir()
        (path / "gen/data").write_text("\n".join(recipe), encoding="utf-8")
        write_json(path / "subtasks.json", {"subtasks": subtasks})
    return stems


def write_json(path: Path, value: dict) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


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
            stems = write_package(staged, package, problem_id, fmt)
            tests = staged / ("testcases" if fmt == ProblemFormat.TMT else "tests")
            tests.mkdir()
            endpoint = settings.endpoints.get(
                "download_testdata", "testdata/%s?type=%s"
            )
            for case_id, stem in zip(package.testcase_ids, stems, strict=True):
                for kind, suffix in (("input", ".in"), ("output", ".out")):
                    response = tioj.get(endpoint % (case_id, kind))
                    if (
                        "attachment"
                        not in response.headers.get("Content-Disposition", "").lower()
                    ):
                        raise TIOJError(
                            f"Expected a testcase attachment for case {case_id} ({kind})"
                        )
                    (tests / (stem + suffix)).write_bytes(response.content)
                    if fmt == ProblemFormat.TMT:
                        manuals = staged / "generator/manual"
                        name = stem.split("-")[1]
                    elif kind == "input":
                        manuals = staged / "gen/manual"
                        name = stem.removesuffix("-01")
                    else:
                        continue
                    manuals.mkdir(parents=True, exist_ok=True)
                    (manuals / (name + suffix)).write_bytes(response.content)
            staged.rename(directory)
    except OSError as exc:
        raise TIOJError(f"Cannot write download to {directory}: {exc}") from exc
