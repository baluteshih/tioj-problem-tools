# Contributing

Issues and pull requests are welcome. For changes that affect existing behavior, include a regression test and update the relevant user guide or reference source.

## Local setup

```bash
git clone https://github.com/baluteshih/tioj-problem-tools.git
cd tioj-problem-tools
uv sync --locked
uv run tioj --help
```

Create a branch for your changes. The project uses Ruff for formatting and linting:

```bash
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest
```

Keep formatting-only changes separate from behavioral changes where practical. Never commit local judge credentials or generated files.

## Documentation

```bash
uv run --locked python scripts/docs_reference.py
uv run --locked --group docs zensical serve
uv run --locked --group docs zensical build --strict
```

Edit English Markdown under `docs/`. The CLI and schema tables are generated from the package by `scripts/docs_reference.py`; change the CLI help or schema itself rather than duplicating its reference details. Commit the regenerated reference pages with your changes; CI checks for stale sections. Add new pages to `zensical.toml` and check internal links.

The docs group is optional and does not affect the installed CLI. Commit `uv.lock` alongside dependency changes. The site is checked on pull requests and deployed to GitHub Pages from `main`.
