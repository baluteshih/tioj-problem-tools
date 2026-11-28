from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import requests

import src.session as session_module
from src.tioj_interactor import TIOJ_Session


HTML = Path(__file__).parent / "fixtures" / "html"


@pytest.fixture
def session():
    client = TIOJ_Session("https://example.invalid/", "users/sign_in")
    client.tioj_session = Mock(spec=requests.Session)
    return client


@pytest.mark.parametrize(
    "method,status", [("get", 200), ("get", 404), ("post", 200), ("post", 500)]
)
def test_http_status_handling(session, method, status):
    response = SimpleNamespace(status_code=status)
    underlying = getattr(session.tioj_session, method)
    underlying.return_value = response
    if status >= 400:
        with pytest.raises(SystemExit) as exc:
            getattr(session, method)("problems/42")
        assert exc.value.code == 1
    else:
        assert getattr(session, method)("problems/42") is response
    assert underlying.call_args.args[0] == "https://example.invalid/problems/42"


def test_form_parsing_and_update(session):
    session.tioj_session.get.return_value = SimpleNamespace(
        status_code=200, content=(HTML / "edit_form.html").read_bytes()
    )
    session.tioj_session.post.return_value = SimpleNamespace(status_code=200)
    data, action = session.get_form("problems/42/edit")
    assert action == "/problems/42"
    assert data["problem[name]"] == "Old title"
    session.submit_form(
        "problems/42/edit", {"problem[name]": "New title"}, deldata=["unused"]
    )
    assert (
        session.tioj_session.post.call_args.args[0]
        == "https://example.invalid/problems/42"
    )
    assert session.tioj_session.post.call_args.kwargs["data"] == {
        "authenticity_token": "test-token",
        "problem[name]": "New title",
        "problem[tag_list]": "dp,graph",
    }


@pytest.mark.parametrize(
    "require_admin,admin,success",
    [(False, False, True), (True, True, True), (True, False, False)],
)
def test_open_session_admin_policy(
    monkeypatch, settings, require_admin, admin, success
):
    settings.default.tioj_url = "https://example.invalid/"
    settings.default.tioj_username = "test-user"
    settings.default.tioj_password = "test-password"
    constructor = Mock()
    client = constructor.return_value
    client.isadmin.return_value = admin
    client.whoami.return_value = "test-user"
    monkeypatch.setattr(session_module, "settings", settings)
    monkeypatch.setattr(session_module, "TIOJ_Session", constructor)
    if success:
        assert session_module.open_session(require_admin) is client
    else:
        with pytest.raises(SystemExit):
            session_module.open_session(require_admin)
    constructor.assert_called_once_with("https://example.invalid/", "users/sign_in")
    client.login.assert_called_once_with("test-user", "test-password")
    assert client.isadmin.called is require_admin


@pytest.mark.parametrize(
    "admin_html,homepage,expected",
    [
        ("<table><tr><td>Admin:</td><td>true</td></tr></table>", "", True),
        (
            "<table><tr><td>Admin:</td><td>false</td></tr></table>",
            '<a href="/edit_announcement">Edit</a>',
            True,
        ),
        (
            "<table><tr><td>Admin:</td><td>false</td></tr></table>",
            "<html></html>",
            False,
        ),
    ],
)
def test_admin_detection(session, monkeypatch, admin_html, homepage, expected):
    monkeypatch.setattr(session, "loggedin", lambda: True)
    monkeypatch.setattr(session, "whoami", lambda: "test-user")
    session.tioj_session.get.side_effect = [
        SimpleNamespace(status_code=200, text=admin_html),
        SimpleNamespace(status_code=200, text=homepage),
    ]
    assert session.isadmin() is expected


def test_disconnected_user(session):
    session.tioj_session.cookies = []
    assert session.loggedin() is False
    assert session.whoami() == ""
    assert session.isadmin() is False
    session.tioj_session.get.assert_not_called()
