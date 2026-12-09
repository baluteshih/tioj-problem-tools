from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from typer.testing import CliRunner

from tioj_problem_tools import cli
from tioj_problem_tools.exceptions import TIOJError
from tioj_problem_tools.problem_handler.download import download_problem
from tioj_problem_tools.problem_handler.edit_problem import edit_problem
from tioj_problem_tools.problem_handler.problem import Problem, ProblemFormat
from tioj_problem_tools.problem_handler.testdata import testcase_limits as upload_limits
from tioj_problem_tools.problem_handler.upload_checker import upload_checker
from tioj_problem_tools.problem_handler.upload_grader import upload_grader
from tioj_problem_tools.problem_handler.upload_subtasks_data import upload_subtasks_data


@pytest.fixture
def download_source(tioj_client):
    form = {
        "problem[name]": "Sum",
        "problem[description]": "Calculate a^ 2.",
        "problem[default_scoring_args]": "white-diff",
        "problem[score_precision]": "4",
        "problem[sample_testdata_attributes][0][input]": "sample only\n",
        "problem[sample_testdata_attributes][0][output]": "sample answer\n",
    }
    tioj_client.get_form.return_value = (form, "/problems/42")
    limits = {
        "time_limit": 1001,
        "vss_limit": None,
        "rss_limit": 131072,
        "output_limit": 8192,
    }
    raw = {
        "id": 42,
        "testdata": [
            {"position": 1, "id": 9, **limits},
            {"position": 0, "id": 72, **limits},
        ],
        "testdata_sets": [
            {"id": 10, "td_list": "0", "score": "30.0", "constraints": "a^ 2"},
            {"id": 20, "td_list": "0-1", "score": "70.0", "constraints": "All cases"},
        ],
    }

    def get(endpoint):
        if endpoint == "problems/42.json":
            return SimpleNamespace(json=lambda **kwargs: raw)
        return SimpleNamespace(
            content=endpoint.encode(),
            headers={"Content-Disposition": 'attachment; filename="same-name.txt"'},
        )

    tioj_client.get.side_effect = get
    return tioj_client, form, raw


@pytest.mark.parametrize("fmt", [ProblemFormat.TPS, ProblemFormat.TMT])
def test_download_round_trip(download_source, settings, tmp_path, fmt, monkeypatch):
    client, _, _ = download_source
    client.close = Mock()
    monkeypatch.setattr(cli, "open_session", Mock(return_value=client))
    monkeypatch.setattr(cli, "settings", settings)
    destination = tmp_path / fmt
    result = CliRunner().invoke(
        cli.app, ["download", "42", str(destination), "--format", fmt]
    )
    assert result.exit_code == 0, (result.output, result.exception)
    client.submit_form.assert_not_called()

    problem = Problem(destination, settings, problem_format=fmt)
    assert problem.metadata["title"] == "Sum"
    assert problem.metadata["score_precision"] == 4
    assert "tioj_problem_id" not in problem.metadata
    assert (
        upload_limits(problem.metadata, settings)[settings.tioj_instance.time_limit]
        == "1001"
    )
    assert problem.samples == [str(destination / "public/examples/00000000")]
    assert (destination / "public/examples/00000000.in").read_text() == "sample only\n"
    assert len(problem.testdata) == 2
    for index, case_id in enumerate((72, 9)):
        assert (
            f"testdata/{case_id}?type=input"
            == (destination / (problem.testdata[index] + ".in")).read_text()
        )
    assert [group["score"] for group in problem.subtasks["subtasks"].values()] == [
        30,
        70,
    ]
    assert len(problem.mapping.tests_map["subtask0000"]) == 1
    assert len(problem.mapping.tests_map["subtask0001"]) == 2

    rows = "".join(
        f"<tr><td>{index}</td><td>{Path(stem).name}.in</td></tr>"
        for index, stem in enumerate(problem.testdata)
    )
    client.get.side_effect = lambda endpoint: SimpleNamespace(
        text="problem[testdata_sets_attributes][new][td_list]"
        if endpoint.endswith("/edit")
        else f"<table><tr></tr>{rows}</table>"
    )
    edit_problem(problem, "99", client, settings)
    assert (
        client.submit_form.call_args.kwargs["data"]["problem[description]"]
        == "Calculate a^ 2."
    )
    upload_subtasks_data(problem, "99", client, settings)
    sent = client.submit_form.call_args.kwargs["data"]
    assert sent["problem[testdata_sets_attributes][0][td_list]"] == "0"
    assert sent["problem[testdata_sets_attributes][0][constraints]"] == "a^ 2"
    assert sent["problem[testdata_sets_attributes][1][td_list]"] == "0-1"


@pytest.mark.parametrize(
    ("change", "error"),
    [
        ("limits", "differing per-testcase limits"),
        ("special", "without special judge"),
        ("score", "integral subtask scores"),
        ("checker", "white-diff checker"),
    ],
)
def test_download_rejects_lossy_conversion(
    download_source, settings, tmp_path, change, error
):
    client, form, raw = download_source
    if change == "limits":
        raw["testdata"][0]["time_limit"] = 2000
    elif change == "special":
        form["problem[specjudge_type]"] = "new"
        form["problem[specjudge_compiler_id]"] = "4"
        form["problem[sjcode]"] = "int main() {}"
    elif change == "checker":
        form["problem[default_scoring_args]"] = "line"
    else:
        raw["testdata_sets"][0]["score"] = "29.5"
    destination = tmp_path / "package"
    with pytest.raises(TIOJError, match=error):
        download_problem(client, settings, "42", destination, ProblemFormat.TMT)
    assert not destination.exists()
    assert all("?type=" not in call.args[0] for call in client.get.call_args_list)


def test_download_does_not_keep_partial_package(download_source, settings, tmp_path):
    client, _, _ = download_source
    original = client.get.side_effect
    client.get.side_effect = lambda endpoint: (
        SimpleNamespace(headers={}, content=b"<html>login</html>")
        if endpoint.endswith("type=output")
        else original(endpoint)
    )
    with pytest.raises(TIOJError, match="Expected a testcase attachment"):
        download_problem(
            client, settings, "42", tmp_path / "package", ProblemFormat.TPS
        )
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("judge_type", ["old", "new"])
def test_tps_special_problem_round_trip(
    download_source, settings, tmp_path, judge_type
):
    client, form, raw = download_source
    form.update(
        {
            "problem[specjudge_type]": judge_type,
            "problem[specjudge_compiler_id]": "4",
            "problem[num_stages]": "3",
            "problem[judge_between_stages]": "1",
            "problem[strict_mode]": "1",
            "problem[interlib_type]": "header",
            "problem[compiler_ids][]": ["2", "7"],
            "problem[verdict_ignore_td_list]": "1",
            "problem[sjcode]": '#include "testlib.h"\nint main() {}\n',
            "problem[interlib]": "int solve(int x);\n",
            "problem[interlib_impl]": '#include "lib0042.h"\nint solve(int x) { return x; }\n',
            "problem[description]": "Include lib0042.h and compute x^2.",
        }
    )
    raw["testdata"][0].update(time_limit=2000, vss_limit=65536, rss_limit=None)
    if judge_type == "new":
        settings.path.checker = "judge/special.cpp"
        settings.path.header = "judge/%s.hpp"
        settings.path.grader = "judge/library.cpp"
    destination = tmp_path / "package"
    download_problem(client, settings, "42", destination, ProblemFormat.TPS)
    assert (destination / settings.path.checker).read_text() == form["problem[sjcode]"]
    assert (destination / (settings.path.header % "tioj-42")).read_text() == form[
        "problem[interlib]"
    ]
    assert (destination / settings.path.grader).read_text() == form[
        "problem[interlib_impl]"
    ]

    problem = Problem(destination, settings)
    field = settings.tioj_instance
    first, second = [
        upload_limits(problem.metadata, settings, name) for name in problem.testdata
    ]
    assert (first[field.time_limit], second[field.time_limit]) == ("1001", "2000")
    assert (first[field.vss_limit], second[field.vss_limit]) == ("", "65536")
    assert (first[field.rss_limit], second[field.rss_limit]) == ("131072", "")

    edit_problem(problem, "99", client, settings)
    sent = client.submit_form.call_args.kwargs["data"]
    assert sent["problem[description]"] == "Include lib0099.h and compute x^2."
    assert sent["problem[specjudge_type]"] == judge_type
    assert sent["problem[specjudge_compiler_id]"] == 4
    assert sent["problem[interlib_type]"] == "header"
    assert sent["problem[num_stages]"] == 3
    assert sent["problem[judge_between_stages]"] == 1
    assert sent["problem[strict_mode]"] == 1
    assert sent["problem[compiler_ids][]"] == [2, 7]
    assert sent["problem[verdict_ignore_td_list]"] == "1"

    upload_checker(problem, "99", client, settings)
    assert (
        client.submit_form.call_args.kwargs["data"]["problem[sjcode]"]
        == form["problem[sjcode]"]
    )
    upload_grader(problem, "99", client, settings)
    assert client.submit_form.call_args.kwargs["data"]["problem[interlib_impl]"] == (
        form["problem[interlib_impl]"].replace("lib0042.h", "lib0099.h")
    )


def test_cli_upload_restores_ignore_positions_after_testdata(monkeypatch, tmp_path):
    handler = Mock()
    handler.init_problem.return_value = (
        SimpleNamespace(
            metadata={
                "code": "test",
                "tioj_native_text": True,
                "verdict_ignore_td_list": "1",
                "specjudge_type": "none",
                "interlib_type": "none",
            }
        ),
        "42",
    )
    monkeypatch.setattr(cli, "problem_handler", handler)
    monkeypatch.setattr(cli, "open_session", Mock())
    result = CliRunner().invoke(cli.app, ["upload-problem", str(tmp_path), "42"])
    assert result.exit_code == 0, (result.output, result.exception)
    calls = [call[0] for call in handler.mock_calls]
    assert calls.index("upload_testdata") < calls.index("edit_problem")


@pytest.mark.parametrize("fmt", [ProblemFormat.TPS, ProblemFormat.TMT])
def test_download_honors_configured_layout_and_form_fields(
    download_source, settings, tmp_path, fmt
):
    client, form, raw = download_source
    settings.endpoints.problem_json = "custom/problem/%s"
    settings.endpoints.download_testdata = "custom/case/%s/%s"
    settings.tioj_instance.auto_parse.title = "custom[title]"
    settings.tioj_instance.auto_parse.banned_compiler_ids = "custom[compilers][]"
    settings.tioj_instance.auto_upload.description = "custom[statement]"
    form["custom[title]"] = form.pop("problem[name]")
    form["custom[statement]"] = form.pop("problem[description]")
    if fmt == ProblemFormat.TPS:
        form["custom[compilers][]"] = ["7"]
    settings.path.auto_upload.description = "text/main.md"
    settings.path.input_suffix = ".input"
    settings.path.output_suffix = ".answer"
    settings.path.public_sample = "examples/published-*"
    settings.path.metadata = "local/metadata.json"
    settings.path.subtasks = "local/groups.json"
    settings.path.gen_file = "generation/plan"
    settings.path.testdata = "dataset/official-*"
    settings.path.tmt_metadata = "local/metadata.yml"
    settings.path.tmt_recipe = "local/recipe"
    settings.path.tmt_testcases = "dataset/generated"

    def get(endpoint):
        if endpoint == "custom/problem/42":
            return SimpleNamespace(json=lambda **kwargs: raw)
        assert endpoint.startswith("custom/case/")
        return SimpleNamespace(
            headers={"Content-Disposition": "attachment"}, content=endpoint.encode()
        )

    client.get.side_effect = get
    destination = tmp_path / "problem"
    download_problem(client, settings, "42", destination, fmt)

    problem = Problem(destination, settings, problem_format=fmt)
    assert problem.metadata["title"] == "Sum"
    assert problem.samples == [str(destination / "examples/published-00000000")]
    assert (destination / "text/main.md").read_text() == "Calculate a^ 2."
    assert len(problem.testdata) == 2
    assert Path(problem.testdata[0] + ".input").read_bytes() == b"custom/case/72/input"
    if fmt == ProblemFormat.TPS:
        assert problem.metadata["banned_compiler_ids"] == [7]
        assert Path(problem.testdata[0]).name == "official-case00000000-01"
        assert (destination / "generation/manual/official-case00000000.input").is_file()
    else:
        assert (destination / "local/recipe").is_file()
        assert Path(problem.testdata[0]).parent == destination / "dataset/generated"


def test_download_rejects_output_paths_outside_package(
    download_source, settings, tmp_path
):
    client, _, _ = download_source
    settings.path.metadata = "../escaped.json"
    with pytest.raises(TIOJError, match="relative path inside the package"):
        download_problem(
            client, settings, "42", tmp_path / "package", ProblemFormat.TPS
        )
    assert not list(tmp_path.iterdir())
