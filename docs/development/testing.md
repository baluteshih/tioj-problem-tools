# Testing and building

The pytest suite uses example settings, temporary TPS and TMT directories, static HTML fixtures and mocked HTTP clients. It does not require a TIOJ account, and tests block live requests through `requests.Session`.

```bash
uv sync --locked
uv run --locked pytest
uv run --locked pytest --cov=tioj_problem_tools --cov-report=term-missing
```

Add focused regression tests that assert externally meaningful behavior, error handling or resulting form data. Use temporary files and mocked responses rather than production judge data.

## CI

GitHub Actions checks Python 3.11 and 3.14, Ruff lint and formatting, and documentation builds. Coverage reports are uploaded as artifacts; there is no enforced minimum coverage threshold yet.

## Packaging smoke checks

```bash
uv build
```

This builds a source distribution and wheel. CI installs the wheel into a fresh virtual environment, runs `scripts/smoke_wheel.py`, and uploads distribution artifacts. The smoke checks exercise the CLI, configuration creation without overwrites, offline problem validation, and bundled header expansion outside the checkout.

The project does not publish to PyPI. Formal versions and downloadable wheels are distributed through GitHub Releases. See [releasing](releasing.md) for the release process.
