# TIOJ Problem Tools

[![CI](https://github.com/baluteshih/tioj-problem-tools/actions/workflows/ci.yml/badge.svg)](https://github.com/baluteshih/tioj-problem-tools/actions/workflows/ci.yml)
[![Documentation](https://github.com/baluteshih/tioj-problem-tools/actions/workflows/docs.yml/badge.svg)](https://baluteshih.github.io/tioj-problem-tools/)

A Python command-line tool for preparing [TPS](https://github.com/ioi-2017/tps) and TMT CMS batch problem packages and working with [TIOJ INFOR Online Judge](https://github.com/TIOJ-INFOR-Online-Judge/tioj).

Verify problem packages locally, upload metadata and testdata, submit solutions, and manage existing problems using configurable TIOJ settings.

## Install

Requires Python 3.11 or newer. Install from GitHub using [uv](https://docs.astral.sh/uv/):

```bash
uv tool install 'git+https://github.com/baluteshih/tioj-problem-tools.git'
tioj init-config
```

Edit `default_settings.toml` in the configuration directory printed by `init-config`, then check your account:

```bash
tioj whoami
tioj --help
tioj --version
```

The project is not published to PyPI. Stable distributions and release notes are available from [GitHub Releases](https://github.com/baluteshih/tioj-problem-tools/releases) when published; notable changes are recorded in [CHANGELOG.md](CHANGELOG.md).

See the [upgrade instructions](https://baluteshih.github.io/tioj-problem-tools/getting-started/installation/#upgrade-an-existing-installation) for existing installations.

## Quickstart

```bash
tioj verify-problem ./apple
tioj upload-problem ./apple new
tioj submit 1234 ./apple/solution/model.cpp --wait
```

Uploading requires administrator permission. Use the actual target problem ID when submitting a solution.

## Documentation

Read the [full documentation](https://baluteshih.github.io/tioj-problem-tools/) for installation, configuration, usage guides, CLI and schema references, development, and troubleshooting. The Markdown source is in [`docs/`](docs/index.md).

## Development

```bash
uv sync --locked
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked python scripts/docs_reference.py
uv run --locked --group docs zensical serve
```

See [Contributing](docs/development/contributing.md) for development and documentation conventions. Issues and pull requests are welcome.

## License

[MIT](LICENSE).
