"""Shared offline fixtures; never use a developer's real TIOJ configuration."""

import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import requests
from dynaconf import Dynaconf

EXAMPLE = (
    Path(__file__).resolve().parents[1]
    / "src/tioj_problem_tools/resources/configs.example"
)


@pytest.fixture(autouse=True)
def block_live_http(monkeypatch):
    def blocked(*args, **kwargs):
        pytest.fail("Tests must mock HTTP instead of contacting a live TIOJ instance")

    monkeypatch.setattr(requests.Session, "request", blocked)


@pytest.fixture
def settings():
    config = Dynaconf(settings_files=[str(p) for p in sorted(EXAMPLE.glob("*.toml"))])
    for field in ("metadata", "solutions", "subtasks"):
        config.default[f"{field}_schema"] = str(EXAMPLE / f"{field}.schema")
    return config


@pytest.fixture
def tioj_client():
    return Mock(
        spec=["get", "get_form", "submit_form", "post", "delete", "whoami", "isadmin"]
    )


@pytest.fixture
def problem_dir(tmp_path):
    def write(name, text):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    write(
        "problem.json",
        json.dumps({"code": "sum", "title": "Sum", "tioj_problem_id": "42"}),
    )
    write("solutions.json", json.dumps({"model.cpp": {"verdict": "model_solution"}}))
    write(
        "subtasks.json",
        json.dumps(
            {
                "subtasks": {
                    "samples": {"index": 0, "score": 0},
                    "full": {"index": 1, "score": 100},
                }
            }
        ),
    )
    write(
        "gen/data", "@subtask samples\ngen 1\n@subtask full\n@include samples\ngen 2\n"
    )
    for name, value in [
        ("tests/0-01", 1),
        ("tests/1-01", 2),
        ("public/examples/01", 3),
    ]:
        write(name + ".in", f"{value} {value}\n")
        write(name + ".out", f"{value * 2}\n")
    write("statement/description.md", "Calculate a^2 using sum.h\n")
    write("solution/model.cpp", "int main() { return 0; }\n")
    return tmp_path


@pytest.fixture
def problem(problem_dir):
    return SimpleNamespace(
        full_path=lambda name: str(problem_dir / name),
        input_suffix=".in",
        output_suffix=".out",
    )
