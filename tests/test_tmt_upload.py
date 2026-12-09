from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from typer.testing import CliRunner

from tioj_problem_tools import cli
from tioj_problem_tools.exceptions import TIOJError
from tioj_problem_tools.problem_handler.problem import Problem


@pytest.fixture
def cms_package(tmp_path):
    (tmp_path / "problem.yaml").write_text(
        """
title: CMS Sum
short_name: cms-sum
judge_convention: cms
problem_type: batch
input_extension: .in
output_extension: .ans
solution:
  type: default
  time_limit: 500 ms
  memory_limit: 128 M
  output_limit: unlimited
checker:
  type: default
"""
    )
    (tmp_path / "recipe").write_text(
        """
@subtask sample 0
print 0
@testset hidden-cases
print 1
@subtask easy 25
@include hidden-cases
@subtask full 75
@include easy
@include sample
@description All cases
print 2
"""
    )
    directory = tmp_path / "testcases"
    directory.mkdir()
    for name in ("1-sample-1", "2-hidden-cases-1", "3-full-1"):
        (directory / f"{name}.in").write_text("1 1\n")
        (directory / f"{name}.ans").write_text("2\n")
    return tmp_path


def test_cms_cli_upload(cms_package, settings, tioj_client, monkeypatch):
    monkeypatch.setattr(cli, "settings", settings)
    monkeypatch.setattr(cli, "open_session", Mock(return_value=tioj_client))
    tioj_client.close = Mock()
    rows = "".join(
        f"<tr><td>{index}</td><td>{name}.in</td></tr>"
        for index, name in enumerate(
            ("1-sample-1", "2-hidden-cases-1", "3-full-1"), start=10
        )
    )
    tioj_client.get.return_value = SimpleNamespace(
        text=(
            '<head><meta name="csrf-param" content="authenticity_token">'
            '<meta name="csrf-token" content="offline"></head>'
            f"<table><tr></tr>{rows}</table>"
        )
    )
    tioj_client.get_form.return_value = ({}, "")
    files_sent = []
    submitted = []

    def submit(endpoint, *, data, files=None, **kwargs):
        if files:
            files_sent.extend(
                (Path(file.name).name, file.read()) for file in files.values()
            )
        submitted.append((endpoint, data.copy()))

    tioj_client.submit_form.side_effect = submit
    result = CliRunner().invoke(cli.app, ["upload-problem", str(cms_package), "42"])
    assert result.exit_code == 0, (result.output, result.exception)
    assert ("3-full-1.ans", b"2\n") in files_sent
    assert len(files_sent) == 6
    metadata = next(data for _, data in submitted if "problem[name]" in data)
    assert metadata["problem[name]"] == "CMS Sum"
    assert metadata["problem[default_scoring_args]"] == "white-diff"
    assert any(
        data.get("problem[sample_testdata_attributes][0][output]") == "2\n"
        for _, data in submitted
    )
    limits = next(
        data for _, data in submitted if settings.tioj_instance.rss_limit in data
    )
    assert limits[settings.tioj_instance.time_limit] == "500"
    assert limits[settings.tioj_instance.vss_limit] == "0"
    assert limits[settings.tioj_instance.rss_limit] == "131072"
    assert limits[settings.tioj_instance.output_limit] == "1048576"
    assert submitted[-1][1]["problem[subtasks_attributes][1][td_list]"] == "11"
    assert submitted[-1][1]["problem[subtasks_attributes][2][td_list]"] == "10-12"
    assert submitted[-1][1]["problem[subtasks_attributes][2][score]"] == "75"


def test_cms_missing_answer(cms_package, settings):
    (cms_package / "testcases/3-full-1.ans").unlink()
    with pytest.raises(TIOJError, match="Missing testcase file"):
        Problem(cms_package, settings)


def test_format_override_with_both_metadata_files(cms_package, settings, monkeypatch):
    (cms_package / "problem.json").write_text("{}")
    monkeypatch.setattr(cli, "settings", settings)
    runner = CliRunner()
    args = ["verify-problem", str(cms_package)]
    for fmt in ("auto", "tps"):
        result = runner.invoke(cli.app, [*args, "--format", fmt])
        assert result.exit_code == 1
        assert "Reading problem as TPS" in result.output
    result = runner.invoke(cli.app, [*args, "--format", "tmt"])
    assert result.exit_code == 0, result.output
    assert "Reading problem as TMT" in result.output


def test_tmt_yaml_schema_reports_nested_field(cms_package, settings):
    path = cms_package / "problem.yaml"
    path.write_text(
        path.read_text().replace("memory_limit: 128 M", "memory_limit: 128")
    )
    with pytest.raises(TIOJError, match=r"problem.yaml: solution\.memory_limit"):
        Problem(cms_package, settings)


@pytest.mark.parametrize("explicit", [False, True])
def test_tmt_schema_override(cms_package, settings, monkeypatch, explicit):
    monkeypatch.setattr("tioj_problem_tools.env.CONFIGS_DIR", str(cms_package))
    schema = cms_package / ("custom.schema" if explicit else "tmt_metadata.schema")
    schema.write_text('{"properties": {"title": {"const": "Custom title"}}}')
    if explicit:
        settings.default.tmt_metadata_schema = "{CONFIGS_DIR}/custom.schema"

    with pytest.raises(TIOJError, match="title.*Custom title"):
        Problem(cms_package, settings)

    problem_file = cms_package / "problem.yaml"
    problem_file.write_text(problem_file.read_text().replace("CMS Sum", "Custom title"))
    assert Problem(cms_package, settings).metadata["title"] == "Custom title"

    problem_file.write_text(
        problem_file.read_text().replace(
            "judge_convention: cms", "judge_convention: icpc"
        )
    )
    with pytest.raises(TIOJError, match="expected a TMT CMS batch problem"):
        Problem(cms_package, settings)


def test_tmt_invalid_custom_schema(cms_package, settings):
    schema = cms_package / "invalid.schema"
    schema.write_text('{"type": "unknown"}')
    settings.default.tmt_metadata_schema = str(schema)
    with pytest.raises(TIOJError, match=r"invalid\.schema: invalid JSON Schema"):
        Problem(cms_package, settings)


def test_cms_verdict_declarations(cms_package, settings):
    (cms_package / "verdicts.yaml").write_text(
        """
- filename: correct.cpp
  verdict: accepted
- filename: partial.cpp
  verdict:
    must: wrong-answer
    never: [accepted]
  except:
    - subtask: easy
      verdict: [accepted]
      score: {min: 0.25, max: 1}
"""
    )
    problem = Problem(cms_package, settings)
    assert problem.solutions["correct.cpp"]["verdict"] == "accepted"
    assert problem.solutions["partial.cpp"]["verdict"]["must"] == "wrong-answer"


def test_cms_rejects_invalid_verdict_declaration(cms_package, settings):
    (cms_package / "verdicts.yaml").write_text("- filename: missing-verdict.cpp\n")
    with pytest.raises(
        TIOJError, match=r"verdicts\.yaml: 0: 'verdict' is a required property"
    ):
        Problem(cms_package, settings)


def test_cms_uses_editable_verdicts_schema(cms_package, settings, monkeypatch):
    monkeypatch.setattr("tioj_problem_tools.env.CONFIGS_DIR", str(cms_package))
    (cms_package / "verdicts.yaml").write_text("[]")
    (cms_package / "tmt_verdicts.schema").write_text('{"type": "array", "minItems": 1}')

    with pytest.raises(TIOJError, match=r"verdicts\.yaml: root:"):
        Problem(cms_package, settings)

    override = cms_package / "custom-verdicts.schema"
    override.write_text('{"type": "array"}')
    settings.default.tmt_verdicts_schema = str(override)
    assert Problem(cms_package, settings).solutions == {}
