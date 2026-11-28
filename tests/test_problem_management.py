import importlib
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from tioj_problem_tools.exceptions import TIOJError
from tioj_problem_tools.problem_handler.create_empty_problem import create_empty_problem
from tioj_problem_tools.problem_handler.edit_problem import edit_problem
from tioj_problem_tools.problem_handler.init_problem import init_problem
from tioj_problem_tools.problem_handler.problem import Problem
from tioj_problem_tools.problem_handler.update_tag import parse_tags, update_tag


def test_create_empty_problem(tioj_client, settings):
    tioj_client.submit_form.return_value.url = "https://example.invalid/problems/42"
    assert create_empty_problem(tioj_client, settings) == "42"
    tioj_client.submit_form.assert_called_once_with(
        "problems/new", data={"problem[visible_state]": "invisible"}
    )


@pytest.mark.parametrize(
    "specified,expected", [("", "42"), ("0007", "7"), ("new", "99")]
)
def test_initialize_problem_id(problem_dir, tioj_client, settings, specified, expected):
    tioj_client.submit_form.return_value.url = "https://example.invalid/problems/99"
    problem, problem_id = init_problem(problem_dir, specified, tioj_client, settings)
    assert problem.metadata["code"] == "sum"
    assert problem_id == expected
    assert tioj_client.submit_form.called is (specified == "new")


@pytest.mark.parametrize("clear", [False, True])
def test_edit_problem_preserves_or_clears_missing_statements(
    problem_dir, tioj_client, settings, clear
):
    problem = Problem(problem_dir, settings)
    edit_problem(problem, "42", tioj_client, settings, clear)
    data = tioj_client.submit_form.call_args.kwargs["data"]
    assert tioj_client.submit_form.call_args.args == ("problems/42/edit",)
    assert data["problem[description]"] == "Calculate a^ 2 using lib0042.h\n"
    assert data["problem[name]"] == "Sum"
    assert ("problem[input]" in data) is clear
    if clear:
        assert data["problem[input]"] == ""


def test_parse_tags():
    assert parse_tags(["dp, graph", "dp", "", "math,"]) == ["dp", "graph", "math"]


@pytest.mark.parametrize(
    "tags,remove,clear,solution,expected",
    [
        (["math", "dp"], False, False, False, "dp,graph,math"),
        (["dp"], True, False, False, "graph"),
        (["math"], False, True, False, "math"),
        ([], False, True, False, ""),
        (["dp"], False, False, False, None),
        (["math"], False, False, True, "dp,graph,math"),
    ],
)
def test_update_tags(tioj_client, settings, tags, remove, clear, solution, expected):
    field = "problem[solution_tag_list]" if solution else "problem[tag_list]"
    tioj_client.get_form.return_value = ({field: "dp,graph"}, "problems/42")
    update_tag(
        "0042",
        tags,
        tioj_client,
        settings,
        remove=remove,
        clear=clear,
        solution=solution,
    )
    if expected is None:
        tioj_client.submit_form.assert_not_called()
    else:
        tioj_client.submit_form.assert_called_once_with(
            "problems/42/edit", data={field: expected}
        )


def test_upload_sample(monkeypatch, problem_dir, tioj_client, settings):
    module = importlib.import_module("tioj_problem_tools.problem_handler.upload_sample")
    clean = Mock()
    monkeypatch.setattr(module, "clean_sample", clean)
    problem = Problem(problem_dir, settings)
    module.upload_sample(problem, "42", tioj_client, settings)
    clean.assert_called_once_with("42", tioj_client, settings)
    tioj_client.submit_form.assert_called_once_with(
        "problems/42/edit",
        data={
            "problem[sample_testdata_attributes][0][input]": "1 1\n",
            "problem[sample_testdata_attributes][0][output]": "2\n",
            "problem[sample_testdata_attributes][0][_destroy]": "false",
        },
    )


def test_upload_subtasks(monkeypatch, problem_dir, tioj_client, settings):
    module = importlib.import_module(
        "tioj_problem_tools.problem_handler.upload_subtasks_data"
    )
    clean = Mock()
    monkeypatch.setattr(module, "clean_subtasks_data", clean)
    monkeypatch.setattr(
        module,
        "get_data_idmap",
        Mock(return_value={"0-01": ["10"], "1-01": ["11", "12"]}),
    )
    problem = Problem(problem_dir, settings)
    module.upload_subtasks_data(problem, "42", tioj_client, settings)
    clean.assert_called_once_with("42", tioj_client, settings)
    data = tioj_client.submit_form.call_args.kwargs["data"]
    assert data["problem[subtasks_attributes][0][td_list]"] == "10"
    assert data["problem[subtasks_attributes][1][td_list]"] == "10-12"
    assert data["problem[subtasks_attributes][1][score]"] == "100"


def test_upload_testdata(monkeypatch, problem_dir, tioj_client, settings):
    module = importlib.import_module(
        "tioj_problem_tools.problem_handler.upload_testdata"
    )
    clean = Mock()
    monkeypatch.setattr(module, "clean_testdata", clean)
    problem = Problem(problem_dir, settings)
    problem.metadata.update(time_limit=1.5, memory_limit=128, rss_limit=32)
    uploaded = []
    handles = []

    def submit(endpoint, data, files):
        assert endpoint == "problems/42/testdata/new"
        assert data == {
            "testdatum[time_limit]": "1500",
            "testdatum[vss_limit]": "131072",
            "testdatum[rss_limit]": "32768",
            "testdatum[output_limit]": "65536",
        }
        uploaded.append(tuple(file.read() for file in files.values()))
        handles.extend(files.values())

    tioj_client.submit_form.side_effect = submit
    module.upload_testdata(problem, "42", tioj_client, settings)
    clean.assert_called_once_with("42", tioj_client, settings)
    assert uploaded == [(b"1 1\n", b"2\n"), (b"2 2\n", b"4\n")]
    assert all(handle.closed for handle in handles)


def test_update_testcase_metadata_only(monkeypatch, problem_dir, tioj_client, settings):
    module = importlib.import_module(
        "tioj_problem_tools.problem_handler.update_testcase"
    )
    monkeypatch.setattr(
        module,
        "get_data_endpointmap",
        Mock(
            return_value={
                "0-01": ["problems/42/testdata/10/edit"],
                "1-01": ["problems/42/testdata/11/edit"],
            }
        ),
    )
    problem = Problem(problem_dir, settings)
    module.update_testcase(problem, "42", tioj_client, settings, update_file=False)
    assert tioj_client.submit_form.call_count == 2
    for call in tioj_client.submit_form.call_args_list:
        assert set(call.kwargs["deldata"]) == {
            "testdatum[test_input]",
            "testdatum[test_output]",
        }
        assert call.kwargs["data"]["testdatum[time_limit]"] == "1000"


def test_reset_problem_keeps_id(monkeypatch, tioj_client, settings):
    module = importlib.import_module(
        "tioj_problem_tools.problem_handler.delete_problem"
    )
    for name in ("clean_testdata", "clean_sample", "clean_subtasks_data"):
        monkeypatch.setattr(module, name, Mock())
    module.delete_problem("42", tioj_client, settings)
    for name in ("clean_testdata", "clean_sample", "clean_subtasks_data"):
        getattr(module, name).assert_called_once_with("42", tioj_client, settings)
    tioj_client.submit_form.assert_called_once()
    assert tioj_client.submit_form.call_args.args == ("problems/42/edit",)
    data = tioj_client.submit_form.call_args.kwargs["data"]
    assert data["problem[visible_state]"] == "invisible"
    assert (
        data["problem[name]"]
        == data["problem[description]"]
        == data["problem[sjcode]"]
        == ""
    )
    tioj_client.delete.assert_not_called()


@pytest.mark.parametrize(
    "submitter,confirmed,deleted",
    [
        ("alice", True, True),
        ("bob", True, False),
        (None, True, False),
        ("alice", False, False),
    ],
)
def test_delete_submission_checks_owner_and_confirmation(
    tioj_client, settings, submitter, confirmed, deleted
):
    module = importlib.import_module(
        "tioj_problem_tools.problem_handler.delete_submission"
    )
    label = (
        f'<a href="/users/{submitter}">{submitter}</a>' if submitter else "Anonymous"
    )
    tioj_client.get.return_value = SimpleNamespace(
        text=f"<strong>Submitter</strong>{label}<strong>Problem</strong>"
    )
    tioj_client.whoami.return_value = "alice"
    confirm = Mock(return_value=confirmed)
    assert (
        module.delete_submission("99", tioj_client, settings, confirm=confirm)
        is deleted
    )
    assert confirm.called is (submitter == "alice")
    if deleted:
        tioj_client.delete.assert_called_once_with("submissions/99", "submissions/99")
    else:
        tioj_client.delete.assert_not_called()


def test_update_metadata(tioj_client, settings):
    from tioj_problem_tools.problem_handler.update_metadata import update_metadata

    update_metadata("0042", "title", "New title", tioj_client, settings)
    tioj_client.submit_form.assert_called_once_with(
        "problems/42/edit", data={"problem[name]": "New title"}
    )


def test_update_unknown_metadata_never_writes(tioj_client, settings):
    from tioj_problem_tools.problem_handler.update_metadata import update_metadata

    with pytest.raises(TIOJError):
        update_metadata("42", "unknown", "value", tioj_client, settings)
    tioj_client.submit_form.assert_not_called()


@pytest.mark.parametrize("kind", ["sample", "subtasks"])
def test_clean_nested_fields_leaves_unrelated_fields(tioj_client, settings, kind):
    from tioj_problem_tools.problem_handler.clean_sample import clean_sample
    from tioj_problem_tools.problem_handler.clean_subtasks_data import (
        clean_subtasks_data,
    )

    sample = "problem[sample_testdata_attributes][0][_destroy]"
    subtask = "problem[subtasks_attributes][1][_destroy]"
    tioj_client.get_form.return_value = (
        {sample: "false", subtask: "false", "problem[name]": "Sum"},
        "/problems/42",
    )
    clean = clean_sample if kind == "sample" else clean_subtasks_data
    clean("42", tioj_client, settings)
    tioj_client.submit_form.assert_called_once_with(
        "problems/42/edit", data={sample if kind == "sample" else subtask: 1}
    )


def test_testdata_list_mappings(tioj_client, settings):
    from pathlib import Path

    from tioj_problem_tools.problem_handler.get_data_endpointmap import (
        get_data_endpointmap,
    )
    from tioj_problem_tools.problem_handler.get_data_idmap import get_data_idmap

    html = Path(__file__).parent / "fixtures" / "html" / "testdata_list.html"
    tioj_client.get.return_value.text = html.read_text()
    assert get_data_idmap("42", tioj_client, settings) == {
        "0-01": ["10"],
        "1-01": ["11", "12"],
    }
    assert get_data_endpointmap("42", tioj_client, settings) == {
        "0-01": ["/problems/42/testdata/10/edit"],
        "1-01": ["/problems/42/testdata/11/edit", "/problems/42/testdata/12/edit"],
    }


def test_upload_checker_and_grader(problem_dir, tioj_client, settings):
    from tioj_problem_tools.problem_handler.upload_checker import upload_checker
    from tioj_problem_tools.problem_handler.upload_grader import upload_grader

    problem = Problem(problem_dir, settings)
    settings.default.replace_headers = ["testlib.h"]
    settings.default.replace_header_paths = str(problem_dir)
    (problem_dir / "testlib.h").write_text("// local test header")
    for name in ("checker/checker.cpp", "grader/cpp/sum.h", "grader/cpp/grader.cpp"):
        path = problem_dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('#include "testlib.h"\n')
    upload_checker(problem, "42", tioj_client, settings)
    assert tioj_client.submit_form.call_args.kwargs["data"] == {
        "problem[sjcode]": "// local test header\n"
    }
    upload_grader(problem, "42", tioj_client, settings)
    assert tioj_client.submit_form.call_args.kwargs["data"] == {
        "problem[interlib]": "// local test header\n",
        "problem[interlib_impl]": "// local test header\n",
    }


def test_update_testcase_reopens_input_for_each_endpoint(
    monkeypatch, problem_dir, tioj_client, settings
):
    module = importlib.import_module(
        "tioj_problem_tools.problem_handler.update_testcase"
    )
    monkeypatch.setattr(
        module,
        "get_data_endpointmap",
        Mock(return_value={"0-01": ["first", "second"], "1-01": ["third"]}),
    )
    problem = Problem(problem_dir, settings)
    calls = []
    handles = []

    def submit(endpoint, data, deldata, files):
        calls.append((endpoint, tuple(handle.read() for handle in files.values())))
        handles.extend(files.values())

    tioj_client.submit_form.side_effect = submit
    module.update_testcase(problem, "42", tioj_client, settings)
    assert calls == [
        ("first", (b"1 1\n", b"2\n")),
        ("second", (b"1 1\n", b"2\n")),
        ("third", (b"2 2\n", b"4\n")),
    ]
    assert all(handle.closed for handle in handles)


def test_upload_closes_files_after_request_failure(
    monkeypatch, problem_dir, tioj_client, settings
):
    module = importlib.import_module(
        "tioj_problem_tools.problem_handler.upload_testdata"
    )
    monkeypatch.setattr(module, "clean_testdata", Mock())
    problem = Problem(problem_dir, settings)
    handles = []

    def submit(endpoint, data, files):
        handles.extend(files.values())
        raise TIOJError("request failed")

    tioj_client.submit_form.side_effect = submit
    with pytest.raises(TIOJError, match="request failed"):
        module.upload_testdata(problem, "42", tioj_client, settings)
    assert len(handles) == 2
    assert all(handle.closed for handle in handles)
