"""Exercise a real wheel installation outside the source checkout (no TIOJ login)."""

import json
import os
import subprocess
import sys
import sysconfig
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import tioj_problem_tools


def main() -> None:
    package = Path(tioj_problem_tools.__file__).resolve()
    assert package.is_relative_to(Path(sysconfig.get_path("purelib")).resolve()), (
        package
    )
    executable = Path(sysconfig.get_path("scripts")) / (
        "tioj.exe" if os.name == "nt" else "tioj"
    )
    assert executable.is_file(), executable

    with TemporaryDirectory(prefix="tioj-wheel-smoke-") as tmp:
        root = Path(tmp)
        env = {**os.environ, "XDG_CONFIG_HOME": str(root / "xdg")}
        env.pop("CONFIGS_DIR", None)
        env.pop("SCRIPT_DIR", None)
        env.pop("PYTHONPATH", None)

        def run(*args: str, command: tuple[str, ...] = (str(executable),)) -> str:
            result = subprocess.run(
                [*command, *args],
                cwd=root,
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            return result.stdout

        assert "init-config" in run("--help")
        assert run("--version").strip() == f"tioj {version('tioj-problem-tools')}"
        assert "upload-problem" in run(
            "--help", command=(sys.executable, "-m", "tioj_problem_tools")
        )
        run("init-config")
        default_config = root / "xdg" / "tioj-problem-tools"
        names = {
            "default_settings.toml",
            "endpoints_settings.toml",
            "path_settings.toml",
            "tioj_instance_settings.toml",
            "metadata.schema",
            "tmt_metadata.schema",
            "tmt_verdicts.schema",
            "solutions.schema",
            "subtasks.schema",
        }
        assert {p.name for p in default_config.iterdir()} == names
        env["CONFIGS_DIR"] = "second-instance"
        run("init-config")
        second_config = root / "second-instance"
        original = second_config / "default_settings.toml"
        contents = original.read_text(encoding="utf-8") + "\n# local customization\n"
        original.write_text(contents, encoding="utf-8")
        run("init-config")
        assert original.read_text(encoding="utf-8") == contents

        problem = root / "problem"
        problem.mkdir()
        (problem / "problem.json").write_text(
            json.dumps({"code": "smoke", "title": "Smoke"})
        )
        (problem / "solutions.json").write_text(
            json.dumps({"main.cpp": {"verdict": "model_solution"}})
        )
        (problem / "subtasks.json").write_text(
            json.dumps({"subtasks": {"samples": {"index": 0, "score": 100}}})
        )
        (problem / "gen").mkdir()
        (problem / "gen/data").write_text("@subtask samples\ngen 1\n")
        (problem / "tests").mkdir()
        (problem / "tests/0-01.in").write_text("1\n")
        (problem / "tests/0-01.out").write_text("1\n")
        assert "Verification done" in run("verify-problem", str(problem))

        check_header = """
from tioj_problem_tools.config import settings
from tioj_problem_tools.helper import replace_header
content = replace_header('#include "testlib.h"', settings)
assert len(content) > 1000
assert '#include "testlib.h"' not in content
"""
        run("-c", check_header, command=(sys.executable,))
    print("Installed wheel smoke checks passed")


if __name__ == "__main__":
    main()
