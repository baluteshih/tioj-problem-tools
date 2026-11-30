"""Generate documentation reference sections from the packaged CLI and schemas."""

import argparse
import json
import re
from importlib.resources import files
from pathlib import Path
from typing import Any

from typer.main import get_command
from typer.testing import CliRunner

from tioj_problem_tools.cli import app

SCHEMAS = files("tioj_problem_tools").joinpath("resources", "configs.example")
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")


def cli_reference() -> str:
    """Capture the actual help of every registered Typer command."""
    runner = CliRunner()
    group = get_command(app)
    sections = []
    for name in [None, *group.commands]:
        args = [name, "--help"] if name else ["--help"]
        result = runner.invoke(
            app,
            args,
            prog_name="tioj",
            color=False,
            terminal_width=100,
            env={"NO_COLOR": "1", "COLUMNS": "100", "TERM": "dumb"},
        )
        if result.exit_code:
            raise RuntimeError(
                f"Could not generate help for {name or 'tioj'}: {result.output}"
            ) from result.exception
        output = "\n".join(
            line.rstrip() for line in ANSI.sub("", result.output).splitlines()
        ).strip()
        label = f"tioj {name}" if name else "tioj"
        sections.append(f"## `{label}`\n\n```text\n{output}\n```")
    return "\n\n".join(sections)


def schema(name: str) -> dict[str, Any]:
    return json.loads(SCHEMAS.joinpath(name + ".schema").read_text(encoding="utf-8"))


def value(value: Any) -> str:
    return "`" + json.dumps(value, ensure_ascii=False).replace("|", "\\|") + "`"


def fields_table(definition: dict[str, Any]) -> str:
    rows = [
        "| Field | Type | Required | Default | Allowed values / constraints |",
        "| --- | --- | --- | --- | --- |",
    ]
    required = definition.get("required", [])
    for key, prop in definition["properties"].items():
        default = value(prop["default"]) if "default" in prop else "—"
        constraints = []
        if "enum" in prop:
            constraints.append(", ".join(value(v) for v in prop["enum"]))
        if "minimum" in prop:
            constraints.append(f"Minimum {prop['minimum']}")
        if "items" in prop:
            constraints.append(f"Items: {prop['items']['type']}")
        rows.append(
            f"| `{key}` | {prop.get('type', 'any')} | {'Yes' if key in required else 'No'} | {default} | {'; '.join(constraints) or '—'} |"
        )
    return "\n".join(rows)


def update_section(markdown: str, marker: str, content: str) -> str:
    """Replace exactly one delimited generated section."""
    start = f"<!-- BEGIN GENERATED_{marker} -->"
    end = f"<!-- END GENERATED_{marker} -->"
    if markdown.count(start) != 1 or markdown.count(end) != 1:
        raise ValueError(f"Missing or duplicate generated section: {marker}")
    first = markdown.index(start) + len(start)
    last = markdown.index(end, first)
    return markdown[:first] + "\n\n" + content + "\n\n" + markdown[last:]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Fail if generated sections are stale."
    )
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1] / "docs" / "reference"
    subtasks = schema("subtasks")
    sections = {
        "cli.md": {"CLI": cli_reference()},
        "metadata.md": {"METADATA": fields_table(schema("metadata"))},
        "schemas.md": {
            "SUBTASKS": fields_table(subtasks),
            "SUBTASK": fields_table(
                subtasks["properties"]["subtasks"]["patternProperties"][".*"]
            ),
            "SOLUTION": fields_table(schema("solutions")["patternProperties"][".*"]),
        },
    }
    stale = []
    for name, entries in sections.items():
        path = root / name
        original = path.read_text(encoding="utf-8")
        updated = original
        for marker, content in entries.items():
            updated = update_section(updated, marker, content)
        if updated != original:
            stale.append(name)
            if not args.check:
                path.write_text(updated, encoding="utf-8")
    if args.check and stale:
        parser.exit(
            1,
            "Stale reference pages: "
            + ", ".join(stale)
            + ". Run python scripts/docs_reference.py.\n",
        )
    print(
        "Reference pages "
        + (
            "are up to date"
            if args.check or not stale
            else "updated: " + ", ".join(stale)
        )
    )


if __name__ == "__main__":
    main()
