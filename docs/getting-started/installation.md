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

## Upgrade an existing installation

Choose the command for how you installed the CLI. The examples upgrade to
`v2.1.0`. For a later release, use its tag or wheel filename from
[GitHub Releases](https://github.com/baluteshih/tioj-problem-tools/releases).

### uv tool installed from GitHub

Reinstall the tool with the release tag you want. This also works when the
previous installation was pinned to an older tag.

```bash
uv tool install --force 'git+https://github.com/baluteshih/tioj-problem-tools.git@v2.1.0'
```

### uv tool installed from a release wheel

Download the new wheel from GitHub Releases, then run this command from the
directory containing it.

```bash
uv tool install --force ./tioj_problem_tools-2.1.0-py3-none-any.whl
```

### Source checkout

Run these commands from your checkout after committing or stashing any local
changes you want to set aside.

```bash
git fetch origin tag v2.1.0
git switch --detach v2.1.0
uv sync --locked
```

### Check the version and refresh configuration

```bash
tioj --version
tioj init-config
```

For a source checkout, use `uv run tioj` in both commands. The version should
be `2.1.0` for the examples above.

Run `init-config` with the same [configuration directory](configuration.md)
you already use. It adds missing files, including the TMT schemas introduced
in `v2.1.0`, and leaves your existing credentials, settings, and custom
schemas in place. It does not add new keys to existing TOML files. See
[configuration](configuration.md) for migrating a legacy `configs/` checkout.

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
