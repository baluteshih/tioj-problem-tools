import json

import pytest

from tioj_problem_tools.exceptions import TIOJError
from tioj_problem_tools.problem_handler.problem import Problem
from tioj_problem_tools.problem_handler.verify_metadata import verify_metadata
from tioj_problem_tools.problem_handler.verify_sample import verify_sample
from tioj_problem_tools.problem_handler.verify_solutions import verify_solutions
from tioj_problem_tools.problem_handler.verify_subtasks import verify_subtasks
from tioj_problem_tools.problem_handler.verify_testdata import verify_testdata


def test_complete_problem(problem_dir, settings):
    problem = Problem(prob_directory=problem_dir, settings=settings)
    assert problem.prob_directory == problem_dir
    assert problem.metadata["type"] == "Batch"
    assert problem.metadata["time_limit"] == 1
    assert problem.model_solution == "model.cpp"
    assert problem.mapping.tests_map == {"samples": {"0-01"}, "full": {"0-01", "1-01"}}
    assert problem.samples == [str(problem_dir / "tests/0-01")]
    assert problem.testdata == [
        str(problem_dir / f"tests/{name}") for name in ("0-01", "1-01")
    ]
    assert problem.subtasks["global_validators"] == []
    assert problem.subtasks["subtask_sensitive_validators"] == []
    assert problem.subtasks["subtasks"]["full"]["validators"] == []
    assert problem.subtasks["subtasks"]["full"]["text"] == ""


@pytest.mark.parametrize(
    "metadata",
    [
        {},
        {"code": "sum", "type": "Bacth"},
        {"code": "sum", "use_public_sample": "true"},
        {"code": "sum", "time_limit": "1"},
    ],
)
def test_invalid_metadata_is_rejected(problem_dir, problem, settings, metadata):
    (problem_dir / "problem.json").write_text(json.dumps(metadata))
    with pytest.raises(TIOJError) as exc:
        verify_metadata(problem, settings)
    assert exc.value.exit_code == 1


@pytest.mark.parametrize(
    "checker,grader,specjudge,interlib",
    [
        (False, False, "none", "none"),
        (True, False, "old", "none"),
        (False, True, "none", "header"),
        (True, True, "old", "header"),
    ],
)
def test_metadata_defaults(
    problem_dir, problem, settings, checker, grader, specjudge, interlib
):
    (problem_dir / "problem.json").write_text(
        json.dumps({"code": "sum", "has_checker": checker, "has_grader": grader})
    )
    verify_metadata(problem, settings)
    assert problem.metadata["specjudge_type"] == specjudge
    assert problem.metadata["interlib_type"] == interlib
    assert problem.metadata["type"] == "Batch"


@pytest.mark.parametrize(
    "grader,choice,expected",
    [
        (False, None, "tests/0-01"),
        (True, None, "public/examples/01"),
        (False, True, "public/examples/01"),
        (True, False, "tests/0-01"),
        (False, False, "tests/0-01"),
        (True, True, "public/examples/01"),
    ],
)
def test_sample_choice(problem_dir, problem, settings, grader, choice, expected):
    problem.metadata = {"has_grader": grader}
    if choice is not None:
        problem.metadata["use_public_sample"] = choice
    verify_sample(problem, settings)
    assert problem.samples == [str(problem_dir / expected)]


def test_custom_sample_path(problem_dir, problem, settings):
    settings.path.public_sample = "tests/1-*"
    problem.metadata = {"use_public_sample": True}
    verify_sample(problem, settings)
    assert problem.samples == [str(problem_dir / "tests/1-01")]


@pytest.mark.parametrize("suffix", [".in", ".out"])
@pytest.mark.parametrize("verify", [verify_sample, verify_testdata])
def test_unpaired_data_is_rejected(problem_dir, problem, settings, suffix, verify):
    problem.metadata = {}
    (problem_dir / f"tests/0-01{suffix}").unlink()
    with pytest.raises(TIOJError) as exc:
        verify(problem, settings)
    assert exc.value.exit_code == 1


@pytest.mark.parametrize(
    "solutions",
    [
        {},
        {
            "a.cpp": {"verdict": "model_solution"},
            "b.cpp": {"verdict": "model_solution"},
        },
    ],
)
def test_requires_exactly_one_model_solution(problem_dir, problem, settings, solutions):
    (problem_dir / "solutions.json").write_text(json.dumps(solutions))
    with pytest.raises(TIOJError) as exc:
        verify_solutions(problem, settings)
    assert exc.value.exit_code == 1


def test_duplicate_subtask_indices(problem_dir, problem, settings):
    path = problem_dir / "subtasks.json"
    data = json.loads(path.read_text())
    data["subtasks"]["full"]["index"] = 0
    path.write_text(json.dumps(data))
    problem.metadata = {"type": "Batch"}
    with pytest.raises(TIOJError) as exc:
        verify_subtasks(problem, settings)
    assert exc.value.exit_code == 1
