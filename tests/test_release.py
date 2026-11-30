"""Check the release metadata contract and the version CLI entry point."""

import runpy
from importlib.metadata import version
from pathlib import Path
from unittest.mock import Mock

import pytest
from typer.testing import CliRunner

from tioj_problem_tools import __version__, cli

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/release.py"
release = runpy.run_path(str(SCRIPT))


def test_cli_version_does_not_log_in(monkeypatch):
    login = Mock()
    monkeypatch.setattr(cli, "open_session", login)
    result = CliRunner().invoke(cli.app, ["--version"])
    assert result.exit_code == 0
    assert result.stdout.strip() == f"tioj {__version__}"
    assert version("tioj-problem-tools") == __version__
    login.assert_not_called()


def test_release_notes_extract_only_matching_version():
    changelog = "# Changelog\n\n## [Unreleased]\n\n## [2.0.0]\n\n### Added\n- Something\n\n## [1.0.3] — Legacy baseline\n\nOlder notes\n"
    assert release["release_notes"](changelog, "2.0.0") == "### Added\n- Something\n"


@pytest.mark.parametrize(
    "changelog",
    [
        "## [1.0.0]\n\nOld\n",
        "## [2.0.0]\n\n",
        "## [2.0.0]\n\nFirst\n\n## [2.0.0]\n\nSecond\n",
    ],
)
def test_release_notes_reject_missing_empty_or_duplicate_heading(changelog):
    with pytest.raises(ValueError):
        release["release_notes"](changelog, "2.0.0")


def test_release_tag_matches_version():
    release["validate_version"]("2.0.0", "2.0.0", "v2.0.0")


@pytest.mark.parametrize(
    "package,distribution,tag",
    [
        ("2.0.0", "2.0.1", "v2.0.0"),
        ("2.0.0", "2.0.0", "v2.0.1"),
        ("02.0.0", "02.0.0", "v02.0.0"),
        ("2.0.0rc1", "2.0.0rc1", "v2.0.0rc1"),
    ],
)
def test_release_rejects_invalid_versions_or_tags(package, distribution, tag):
    with pytest.raises(ValueError):
        release["validate_version"](package, distribution, tag)
