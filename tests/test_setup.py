"""Smoke checks for the local configuration and development setup."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "src/tioj_problem_tools/resources/configs.example"


@pytest.mark.parametrize("config_mode", ["default", "absolute", "relative"])
def test_example_configuration_can_be_loaded(tmp_path, config_mode):
    env = {**os.environ, "XDG_CONFIG_HOME": str(tmp_path)}
    env.pop("SCRIPT_DIR", None)
    env.pop("CONFIGS_DIR", None)
    config_dir = tmp_path / (
        "tioj-problem-tools" if config_mode == "default" else "configs-custom"
    )
    shutil.copytree(EXAMPLE, config_dir)
    if config_mode == "absolute":
        env["CONFIGS_DIR"] = str(config_dir)
    elif config_mode == "relative":
        env["CONFIGS_DIR"] = os.path.relpath(config_dir, ROOT)
    script = """
from pathlib import Path
from tioj_problem_tools.config import settings
from tioj_problem_tools.helper import expand_settings_variable

assert settings.default.tioj_url == ''
assert settings.default.tioj_username == ''
assert settings.default.tioj_password == ''
assert settings.path.sample == 'tests/0-*'
assert settings.path.public_sample == 'public/examples/*'
for field in ('metadata_schema', 'solutions_schema', 'subtasks_schema'):
    assert Path(expand_settings_variable(settings.default[field])).is_file()
"""
    subprocess.run([sys.executable, "-c", script], cwd=ROOT, env=env, check=True)


def test_cli_help_does_not_require_local_credentials(monkeypatch):
    from typer.testing import CliRunner

    from tioj_problem_tools import cli as tioj

    def unexpected_login(*args, **kwargs):
        pytest.fail("Help must not log in to TIOJ")

    monkeypatch.setattr(tioj, "open_session", unexpected_login)
    result = CliRunner().invoke(tioj.app, ["--help"])
    assert result.exit_code == 0
    assert "upload-problem" in result.stdout


def test_config_resolution_precedence(monkeypatch, tmp_path):
    from tioj_problem_tools.env import get_config_dir

    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.delenv("CONFIGS_DIR", raising=False)
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    assert get_config_dir() == tmp_path / ".config" / "tioj-problem-tools"
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg"))
    assert get_config_dir() == tmp_path / "xdg" / "tioj-problem-tools"
    monkeypatch.setenv("CONFIGS_DIR", str(tmp_path / "instance"))
    assert get_config_dir() == tmp_path / "instance"
    monkeypatch.setenv("CONFIGS_DIR", "relative-instance")
    assert get_config_dir() == (Path.cwd() / "relative-instance").resolve()
    monkeypatch.delenv("CONFIGS_DIR")
    monkeypatch.setenv("XDG_CONFIG_HOME", "relative-xdg")
    assert get_config_dir() == tmp_path / ".config" / "tioj-problem-tools"


def test_init_config_creates_only_missing_files(tmp_path):
    from tioj_problem_tools.config import init_config

    directory = tmp_path / "instance"
    directory.mkdir()
    existing = directory / "default_settings.toml"
    existing.write_text("# my existing settings\n")
    created, skipped = init_config(directory)
    names = {path.name for path in EXAMPLE.iterdir() if path.is_file()}
    assert set(created) == names - {existing.name}
    assert skipped == [existing.name]
    assert existing.read_text() == "# my existing settings\n"
    for name in created:
        assert (directory / name).read_bytes() == (EXAMPLE / name).read_bytes()
    assert init_config(directory) == ([], sorted(names))


def test_cli_init_config_and_missing_config(tmp_path):
    directory = tmp_path / "instance"
    env = {**os.environ, "CONFIGS_DIR": str(directory)}
    # Run away from the checkout to ensure the CLI does not need its root.
    command = [sys.executable, "-m", "tioj_problem_tools"]
    before = subprocess.run(
        [*command, "verify-problem", str(tmp_path)],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
    )
    assert before.returncode == 1
    assert "tioj init-config" in before.stdout
    assert not directory.exists()
    subprocess.run([*command, "init-config"], cwd=tmp_path, env=env, check=True)
    assert (directory / "metadata.schema").is_file()
    assert (directory / "tmt_metadata.schema").is_file()
    assert (directory / "tmt_verdicts.schema").is_file()
    (directory / "default_settings.toml").write_text("# retained\n")
    subprocess.run([*command, "init-config"], cwd=tmp_path, env=env, check=True)
    assert (directory / "default_settings.toml").read_text() == "# retained\n"


def test_bundled_header_available(settings):
    from tioj_problem_tools.helper import replace_header

    content = replace_header('#include "testlib.h"\nint main() {}', settings)
    assert len(content) > 1000
    assert '#include "testlib.h"' not in content
    assert content.endswith("\nint main() {}")
