from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import tioj_problem_tools.submit as submit
from tioj_problem_tools.exceptions import TIOJError

HTML = Path(__file__).parent / "fixtures" / "html"
COMPILERS = [("c++17", "c++17/GNU C++", "17"), ("python3", "python3/Python 3", "93")]


def test_compilers_read_actual_ids(tioj_client, settings):
    tioj_client.get.return_value.text = (HTML / "compiler_form.html").read_text()
    assert submit.get_compilers("42", tioj_client, settings) == COMPILERS
    tioj_client.get.assert_called_once_with("problems/42/submissions/new")


@pytest.mark.parametrize(
    "html", ["<html></html>", '<select name="submission[compiler_id]"></select>']
)
def test_missing_compilers_rejected(tioj_client, settings, html):
    tioj_client.get.return_value.text = html
    with pytest.raises(TIOJError):
        submit.get_compilers("42", tioj_client, settings)


@pytest.mark.parametrize(
    "compiler,path,expected",
    [
        (None, "a.CPP", ("c++17", "17")),
        (None, "a.py", ("python3", "93")),
        ("cpp", "a.py", ("c++17", "17")),
        ("PYTHON", "a.cpp", ("python3", "93")),
        ("c++17/GNU C++", "a.py", ("c++17", "17")),
    ],
)
def test_compiler_resolution(settings, compiler, path, expected):
    assert submit.resolve_compiler(compiler, path, COMPILERS, settings) == expected


@pytest.mark.parametrize(
    "compiler,path",
    [(None, "a"), (None, "a.xyz"), ("not-offered", "a.cpp"), (None, "a.c")],
)
def test_unknown_compiler_rejected(settings, compiler, path):
    with pytest.raises(TIOJError):
        submit.resolve_compiler(compiler, path, COMPILERS, settings)


def test_final_verdict_and_maximum_time(tioj_client, settings):
    tioj_client.get.return_value.text = (HTML / "submission_final.html").read_text()
    assert submit.get_verdict("99", tioj_client, settings) == ("Accepted", "100", False)
    assert submit.get_max_time("99", tioj_client, settings) == 12.5


def test_waiting_verdict_without_score(tioj_client, settings):
    tioj_client.get.return_value.text = (
        '<div id="verdict">queued</div><i id="waiting-icon"></i>'
    )
    assert submit.get_verdict("99", tioj_client, settings) == ("queued", "", True)
    assert submit.get_max_time("99", tioj_client, settings) is None


@pytest.mark.parametrize(
    "timeout,finish_at,sleeps,success",
    [
        (1, None, [1], False),
        (3, None, [2, 1], False),
        (2, 2, [2], True),
        (0, 4, [2, 2], True),
        (-1, None, [], False),
    ],
)
def test_wait_timeout(
    monkeypatch, tioj_client, settings, timeout, finish_at, sleeps, success
):
    now = 0
    actual_sleeps = []

    def sleep(seconds):
        nonlocal now
        actual_sleeps.append(seconds)
        now += seconds

    def verdict(*args):
        return (
            ("Accepted", "100", False)
            if finish_at is not None and now >= finish_at
            else ("queued", "", True)
        )

    poll = Mock(side_effect=verdict)
    monkeypatch.setattr(
        submit, "time", SimpleNamespace(monotonic=lambda: now, sleep=sleep)
    )
    monkeypatch.setattr(submit, "get_verdict", poll)
    if success:
        assert submit.wait_for_verdict("99", tioj_client, settings, timeout) == (
            "Accepted",
            "100",
        )
    else:
        with pytest.raises(TIOJError):
            submit.wait_for_verdict("99", tioj_client, settings, timeout)
    assert actual_sleeps == sleeps
    if timeout < 0:
        poll.assert_not_called()


@pytest.mark.parametrize("accepted", [True, False])
def test_submit_response_and_payload(tmp_path, tioj_client, settings, accepted):
    path = tmp_path / "solution.cpp"
    path.write_text("int main() { return ORIGINAL; }")
    tioj_client.get.return_value.text = (HTML / "compiler_form.html").read_text()
    tioj_client.submit_form.return_value.url = (
        "https://example.invalid/submissions/99"
        if accepted
        else "https://example.invalid/problems/42/submissions/new"
    )
    args = ("0042", str(path), None, [("ORIGINAL", "0")], tioj_client, settings)
    if accepted:
        submit.submit_submission(*args)
    else:
        with pytest.raises(TIOJError):
            submit.submit_submission(*args)
    tioj_client.submit_form.assert_called_once_with(
        "problems/42/submissions/new",
        data={
            "submission[compiler_id]": "17",
            "submission[code_content_attributes][code]": "int main() { return 0; }",
            "submission[code_file]": ("", None, "application/octet-stream"),
        },
        multipart=True,
    )
