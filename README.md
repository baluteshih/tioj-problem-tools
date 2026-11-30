# TIOJ Problem Tools
**The project is not well tested. Issues or pull requests are welcome to improve us.**

tioj-problem-tools is a python tool for assisting [TIOJ INFOR Online Judge](https://github.com/TIOJ-INFOR-Online-Judge/tioj) problem setting.

By using a specific format base on [Task Preparation System](https://github.com/ioi-2017/tps), problem setters can obtain a command-line interface to conveniently set up problems and then upload them onto a TIOJ-format online judge.

To be short, tioj-problem-tools parses TPS-format problem directories and uses the front-end interface to interact with TIOJ. To deal with custom TIOJ-format, tioj-problem-tools also provides [toml](https://toml.io/en/) configuration files and [JSON schema](https://json-schema.org/understanding-json-schema/index.html) for users to customize their formats.

## Installation

Use Python 3.11 or newer. The recommended installation tool is [uv](https://docs.astral.sh/uv/).
Install directly from GitHub:

```bash
uv tool install 'git+https://github.com/baluteshih/tioj-problem-tools.git'
```

The project is not published to PyPI. Once a release is available, you can install a specific
Git tag or download its wheel from GitHub Releases and install it with `uv tool install <wheel-file>`.
`pipx install` and standard pip installation remain alternatives for users without uv.

For a source checkout, use `uv sync` to create the project environment and install dependencies
from the tracked lockfile. Run the tools with `uv run tioj`, or activate `.venv` if preferred.
The legacy `python -m pip install -r requirement.txt` command also works from the repository root
inside a virtual environment.

## Usage

Initialize your configuration before the first use:

```bash
tioj init-config
tioj --help
```

The command creates missing files without overwriting existing ones. Edit `default_settings.toml`
in your configuration directory with your TIOJ URL and username. Leave the password blank to enter
it interactively (the URL and username may also be left blank for prompts).

The configuration directory is chosen in this order:

1. `CONFIGS_DIR`, if set (absolute or relative to the working directory).
2. `$XDG_CONFIG_HOME/tioj-problem-tools`, if `XDG_CONFIG_HOME` is an absolute path.
3. `~/.config/tioj-problem-tools`.

To work with multiple TIOJ instances, use different configuration directories:

```bash
CONFIGS_DIR=~/.config/tioj-local tioj init-config
# Edit ~/.config/tioj-local/default_settings.toml and any instance-specific settings.
CONFIGS_DIR=~/.config/tioj-local tioj whoami
```

**Upgrading an existing checkout:** Keep a backup of your previous `configs/` directory, including
local values. To continue using it in place, set `CONFIGS_DIR` to that directory and run
`tioj init-config` to create missing files. Alternatively, initialize the new default directory
and transfer your custom values into it. Existing configuration files are not overwritten; compare
older files with the bundled templates to add any newly required keys. The old `configs/` and
`configs-*` directories at the repository root remain Git-ignored.

The default schemas and header files are packaged with the application, so no repository checkout
is needed. `python -m tioj_problem_tools` also works; after an editable installation, the old
`python tioj.py` entry point remains available in the source checkout.

## Features

### Upload only the parts you changed

`upload-problem` uploads everything by default. Passing `--update-*` uploads only the parts you
name, while passing `--no-update-*` uploads everything but those, which is an effective speed up
when the testcases are unchanged.

### Prettify command line interface

With the help of [Typer](https://typer.tiangolo.com/) and [Rich](https://rich.readthedocs.io/en/stable/introduction.html), tioj-problem-tools has a pretty interface. Make users have a comfortable experience.

### JSON verification via JSON schema

tioj-problem-tools use the [python implementation](https://python-jsonschema.readthedocs.io/en/stable/) of [JSON schema](https://json-schema.org/understanding-json-schema/index.html) to set up proper verificatifor the json files in tps directories. Users can also modify the schema to fit their requirements.

### Choose whether to use public samples

Sample paths are configurable in `path_settings.toml`: `sample` defaults to `tests/0-*`
and `public_sample` defaults to `public/examples/*`. By default, problems with a grader use
`public_sample`, and other problems use `sample`. To override this per problem, set
`use_public_sample` in `problem.json` to `true` for `public_sample` or `false` for `sample`.
This does not change the testdata path.

```json
{ "code": "apple", "use_public_sample": true }
```

### Reset a problem without losing its number

Deleting a problem on TIOJ frees its number for reuse by an unrelated problem. `delete-problem`
instead strips a problem back to the state of a freshly created empty one, so a retired number
stays yours and can be filled in again later by `upload-problem`.

### Neat config files

The bundled resources in `src/tioj_problem_tools/resources/configs.example/` provide the default TOML settings and JSON schemas. Use `tioj init-config` and edit your selected configuration directory without modifying the tracked examples.

### Edit the tags without knowing what is already there

`upload-problem` writes the whole `tag_list` from `problem.json`, which makes it awkward to
touch one tag on a problem that is tagged on TIOJ but not in its directory. `update-tag` reads
the current tags back first and edits them in place, so adding one keeps the rest.
```
tioj update-tag 1234 dp graph      # add two tags
tioj update-tag 1234 dp --remove   # drop one
tioj update-tag 1234 dp --clear    # replace everything with dp
tioj update-tag 1234 --clear       # no tags at all
```
Pass `--solution` to edit the solution tags instead. A single argument may hold several tags
separated by commas, the way TIOJ itself stores them.

## Development

Sync the project environment and run the development tools:

```bash
uv sync --locked
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest
uv run --locked pytest --cov=tioj_problem_tools --cov-report=term-missing
```

Runtime dependencies and the development dependency group are defined in `pyproject.toml`.
Commit `uv.lock` whenever dependencies change; use `uv lock --upgrade` when deliberately updating
locked versions. Developers using standard pip can install with `python -m pip install -e . --group dev`
(with pip 25.1 or newer) in a virtual environment.

Tests use example settings, temporary TPS problem directories, static HTML fixtures, and
mocked HTTP interactions. No TIOJ account or local configuration is required. The test suite
blocks live requests through `requests.Session` to avoid accidental changes to an instance.

GitHub Actions runs the test suite and produces coverage reports on Python 3.11 and 3.14 for
pull requests and pushes to `main`. All Python source and test code must pass Ruff lint and
formatting checks. Coverage is reported without a minimum threshold for now.

Build and validate the Python distributions with `uv build`. CI installs the wheel in a
new environment and checks the CLI, configuration setup, and bundled resources from outside the
checkout. The project does not publish to PyPI.

## Todolist

- Allow uploading testcases without tps directory format validation.
- Allow "Banned compilers" when editing TIOJ problem's metadata.
- A more comfortable usage for replacing the strings.
- Testing.
- Interactive CLI.
