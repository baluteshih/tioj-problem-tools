# Installation

TIOJ Problem Tools requires Python 3.11 or newer. The recommended installation tool is [uv](https://docs.astral.sh/uv/getting-started/installation/).

## Install the CLI from GitHub

Install uv for your platform, then run:

```bash
uv tool install 'git+https://github.com/baluteshih/tioj-problem-tools.git'
tioj --help
tioj --version
```

The command installs a separate tool environment and exposes `tioj` on your PATH. If the executable is not found, follow uv's PATH instructions (for example, `uv tool update-shell`) and restart your shell.

This project is not published to PyPI. Prefer installing a specific Git tag or downloading its wheel from [GitHub Releases](https://github.com/baluteshih/tioj-problem-tools/releases) when available:

```bash
uv tool install './tioj_problem_tools-<version>-py3-none-any.whl'
```

Replace the placeholder with the downloaded filename.

## From a source checkout

```bash
git clone https://github.com/baluteshih/tioj-problem-tools.git
cd tioj-problem-tools
uv sync --locked
uv run tioj --help
```

Use `uv run tioj` in the checkout, or activate the project's `.venv`. The original `python tioj.py` entry point remains available after an editable installation. `python -m tioj_problem_tools` is also supported.

If you prefer pipx, install the same Git URL with `pipx install`. In a Python virtual environment, `python -m pip install -e .` installs the source checkout; `python -m pip install -r requirement.txt` is a compatibility entry point.

Next, [initialize a configuration](configuration.md).
