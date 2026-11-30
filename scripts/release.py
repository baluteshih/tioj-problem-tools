"""Validate release metadata and extract the matching changelog section."""

import argparse
import re
from importlib.metadata import version as installed_version
from pathlib import Path

from tioj_problem_tools import __version__

STABLE_VERSION = re.compile(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)")


def release_notes(changelog: str, version: str) -> str:
    """Extract one nonempty version section, excluding other releases."""
    pattern = re.compile(r"^## \[([^\]]+)\](?:[ \t]+(?:—|-).*)?[ \t]*$", re.MULTILINE)
    headings = list(pattern.finditer(changelog))
    matches = [
        index for index, heading in enumerate(headings) if heading.group(1) == version
    ]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one changelog heading for {version}")
    index = matches[0]
    end = headings[index + 1].start() if index + 1 < len(headings) else len(changelog)
    notes = changelog[headings[index].end() : end].strip()
    if not notes:
        raise ValueError(f"Changelog section for {version} is empty")
    return notes + "\n"


def validate_version(version: str, distribution: str, tag: str | None = None) -> None:
    """Check the stable version, package metadata, and optional annotated tag name."""
    if STABLE_VERSION.fullmatch(version) is None:
        raise ValueError(
            f"Expected a stable MAJOR.MINOR.PATCH version, got {version!r}"
        )
    if distribution != version:
        raise ValueError(
            f"Installed distribution version {distribution!r} does not match {version!r}"
        )
    if tag is not None and tag != f"v{version}":
        raise ValueError(f"Tag {tag!r} does not match expected v{version}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", help="Validate a release tag such as v2.0.0.")
    parser.add_argument(
        "--notes-file", type=Path, help="Write the release notes to this file."
    )
    args = parser.parse_args()
    try:
        validate_version(__version__, installed_version("tioj-problem-tools"), args.tag)
        changelog = Path(__file__).resolve().parents[1] / "CHANGELOG.md"
        notes = release_notes(changelog.read_text(encoding="utf-8"), __version__)
    except ValueError as exc:
        parser.error(str(exc))
    if args.notes_file:
        args.notes_file.write_text(notes, encoding="utf-8")
    print(f"Release metadata verified: v{__version__}")


if __name__ == "__main__":
    main()
