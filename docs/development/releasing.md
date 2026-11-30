# Releasing

TIOJ Problem Tools uses [Semantic Versioning](https://semver.org/), with stable versions in `MAJOR.MINOR.PATCH` form and annotated Git tags named `vMAJOR.MINOR.PATCH`.

| Version component | When to increment |
| --- | --- |
| PATCH | Backward-compatible bug fixes. |
| MINOR | Backward-compatible functionality. |
| MAJOR | Breaking changes to the supported CLI or configuration contract. |

The version is defined only in `src/tioj_problem_tools/__init__.py`; setuptools reads it into the package metadata. `tioj --version` reports it, and `uv.lock` locks dependencies; the project version remains dynamically sourced from `__version__`. The [changelog](https://github.com/baluteshih/tioj-problem-tools/blob/main/CHANGELOG.md) records notable changes.

## Prepare a release PR

1. Update `__version__` to the intended version and move notable changes from the Unreleased section into a matching version heading in `CHANGELOG.md`.
2. Run `uv lock` to check whether dependency or project metadata changes require a lockfile update.
3. Regenerate CLI/schema reference sections if necessary.
4. Run the metadata validation, test suite, and build checks:

```bash
uv sync --locked --group docs
uv run --locked python scripts/release.py
uv run --locked python scripts/docs_reference.py
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked --group docs zensical build --strict
uv build
```

Open and review the PR. Release-preparation PRs run a non-publishing build of the release workflow. On the merged `main`, you can manually run the **Release** workflow as a preflight to build and validate artifacts without publishing anything.

## Publish a stable release

After the release PR is merged and CI passes, create an annotated tag on its commit on `main`. For example, after preparing version `2.0.0`:

```bash
git switch main
git pull --ff-only
git tag -a v2.0.0 -m 'Release v2.0.0'
git push origin v2.0.0
```

The tag-triggered GitHub Actions workflow verifies that the tag is annotated, points to `main` history, and matches the package version and changelog. It runs the test suite, style checks, documentation build, and fresh wheel installation check. Only after those checks pass does it create the GitHub Release with its wheel, source archive, and the matching changelog section.

A manual workflow run does not create a release. The project is not published to PyPI. Users can install the wheel attached to a GitHub Release or install directly from its Git tag.

## Historical versions

The legacy project recorded versions internally before it had a formal release workflow. Historical tags can be added independently after matching old version declarations to their original commits. Such tags identify the older source snapshots, not retroactively published package artifacts. Never move a tag once it has been published.
