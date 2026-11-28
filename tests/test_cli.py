from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from typer.testing import CliRunner

from tioj_problem_tools import cli as tioj

HANDLERS = {
    "metadata": "edit_problem",
    "sample": "upload_sample",
    "checker": "upload_checker",
    "grader": "upload_grader",
    "testdata": "upload_testdata",
    "subtasks-data": "upload_subtasks_data",
}


@pytest.mark.parametrize(
    "flags,expected",
    [
        ([], set(HANDLERS)),
        (["--update-sample", "--update-checker"], {"sample", "checker"}),
        (["--no-update-testdata"], set(HANDLERS) - {"testdata"}),
        (["--update-metadata", "--clear-missing-statements"], {"metadata"}),
    ],
)
def test_upload_selection(monkeypatch, problem_dir, settings, flags, expected):
    login = Mock()
    handler = Mock()
    handler.init_problem.return_value = (
        SimpleNamespace(
            metadata={"code": "sum", "specjudge_type": "old", "interlib_type": "header"}
        ),
        "42",
    )
    monkeypatch.setattr(tioj, "open_session", login)
    monkeypatch.setattr(tioj, "problem_handler", handler)
    monkeypatch.setattr(tioj, "settings", settings)
    result = CliRunner().invoke(
        tioj.app, ["upload-problem", str(problem_dir), "42", *flags]
    )
    assert result.exit_code == 0, result.output
    login.assert_called_once_with(require_admin=True)
    assert {
        key for key, name in HANDLERS.items() if getattr(handler, name).called
    } == expected
    if "--clear-missing-statements" in flags:
        assert handler.edit_problem.call_args.args[-1] is True


@pytest.mark.parametrize(
    "args",
    [
        ["upload-problem", ".", "42", "--update-sample", "--no-update-testdata"],
        ["submit", "42", "main.cpp", "--wait-timeout", "-1"],
        ["submit", "42", "main.cpp", "--max-time"],
        ["update-tag", "42", "dp", "--remove", "--clear"],
        ["delete-problem", "invalid"],
        ["delete-submission", "invalid"],
    ],
)
def test_invalid_arguments_do_not_log_in(monkeypatch, args):
    login = Mock()
    monkeypatch.setattr(tioj, "open_session", login)
    result = CliRunner().invoke(tioj.app, args)
    assert result.exit_code != 0
    login.assert_not_called()


@pytest.mark.parametrize("answer,deleted", [("n\n", False), ("y\n", True)])
def test_delete_problem_requires_confirmation(monkeypatch, answer, deleted):
    login = Mock()
    handler = Mock()
    monkeypatch.setattr(tioj, "open_session", login)
    monkeypatch.setattr(tioj, "problem_handler", handler)
    result = CliRunner().invoke(tioj.app, ["delete-problem", "0042"], input=answer)
    assert handler.delete_problem.called is deleted
    if deleted:
        assert result.exit_code == 0
        assert handler.delete_problem.call_args.args[0] == "42"
    else:
        assert result.exit_code != 0


def test_verify_problem_cli(monkeypatch, settings, problem_dir):
    monkeypatch.setattr(tioj, "settings", settings)
    result = CliRunner().invoke(tioj.app, ["verify-problem", str(problem_dir)])
    assert result.exit_code == 0, result.output
    assert "Verification done" in result.output


def test_application_error_is_rendered_and_session_is_closed(monkeypatch):
    from tioj_problem_tools.exceptions import TIOJError

    login = Mock()
    login.return_value.whoami.side_effect = TIOJError("expected failure", exit_code=3)
    monkeypatch.setattr(tioj, "open_session", login)
    result = CliRunner().invoke(tioj.app, ["whoami"])
    assert result.exit_code == 3
    assert "Error: expected failure" in result.output
    login.return_value.close.assert_called_once()


def test_missing_problem_metadata_has_friendly_error(monkeypatch, settings, tmp_path):
    monkeypatch.setattr(tioj, "settings", settings)
    result = CliRunner().invoke(tioj.app, ["verify-problem", str(tmp_path)])
    assert result.exit_code == 1
    assert "Error:" in result.output
    assert "problem.json" in result.output
