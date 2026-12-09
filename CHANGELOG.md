# Changelog

Notable changes to TIOJ Problem Tools are documented here. Versions follow [Semantic Versioning](https://semver.org/). Release dates and downloadable distributions are recorded in [GitHub Releases](https://github.com/baluteshih/tioj-problem-tools/releases).

## [Unreleased]

## [2.1.0]

### Added

- Verify, upload, and update generated [TMT](https://github.com/Task-Management-Tools/tmt-cli) CMS batch packages with standalone solutions and the default checker. The importer reads testcase extensions from `problem.yaml` and preserves subtask scores and inherited testcase membership from `recipe`.
- Select TPS or TMT explicitly with `--format tps` or `--format tmt` on `verify-problem`, `upload-problem`, and `update-testcase`. The default auto-detection prefers TPS if both metadata files are present.
- Validate TMT metadata and optional `verdicts.yaml` using editable JSON schemas. Run `tioj init-config` to add the schema files to an existing configuration directory.
- Document TPS and TMT package layouts and upload workflows side by side.

## [2.0.0]

The first formally tagged release consolidates the maintenance work and features added since the legacy `1.0.3` version. It introduces an installable CLI, a local configuration workflow, an offline regression suite, and a documentation site.

### Added

- Installable `tioj` console command and `python -m tioj_problem_tools` entry point.
- `tioj init-config` creates missing local settings and schemas without overwriting existing files.
- `tioj --version` reports the installed project version.
- Selective problem uploads using positive `--update-*` or negative `--no-update-*` options.
- Optional public-sample selection per problem, configurable statement clearing, and in-place tag updates.
- Commands for resetting a problem while retaining its ID and deleting submissions, with confirmation and ownership checking where applicable.
- Runtime compiler discovery, compiler aliases and extension-based selection, verdict polling, configurable wait timeout, and maximum testcase time reporting.
- Automated regression tests, coverage reports, Ruff checks, wheel-installation smoke tests, and English documentation with automatically generated CLI and schema reference sections.

### Changed

- Python 3.11 or newer is required. The supported import package is now `tioj_problem_tools` rather than `src`.
- User configuration is local and excluded from Git. The default location is `$XDG_CONFIG_HOME/tioj-problem-tools` or `~/.config/tioj-problem-tools`; `CONFIGS_DIR` explicitly overrides it.
- Example configuration, schemas, and `testlib.h` are bundled with the installed package.
- Development uses uv with a committed lockfile. Distribution is through GitHub Releases and Git installation, not PyPI.
- CLI errors are handled consistently; HTTP requests have connection and read timeouts, and sessions and upload files are closed after use.
- Subtask testcase IDs are written using TIOJ's compact range notation.

### Fixed

- Missing problem type now defaults to `Batch`; invalid types are rejected.
- Subtask schema defaults and sample/testdata pairing validation are covered by regression tests.
- Metadata and tag updates no longer depend on Dynaconf's removed private mapping fields.
- Compiler IDs are read from the judge rather than assumed; refused submissions are reported as errors.
- Verdict polling respects short timeouts, rejects negative values before submission, and avoids ending the wait prematurely.
- Repeated testcase uploads reopen files, avoiding reuse of already-consumed file streams.
- Login detection no longer assumes a fixed number of cookies; it uses the authenticated navigation links.

### Upgrade from legacy installations

Back up existing `configs/` files before updating an old checkout. Initialize the new configuration directory with `tioj init-config` and transfer your customized values, or point `CONFIGS_DIR` at the existing directory and update missing keys from the bundled examples. Existing files are not overwritten. The `python tioj.py` wrapper remains available after an editable installation, but the recommended entry point is `tioj`.

## [1.0.3] — Legacy baseline

The earlier project recorded this version internally but did not publish Git tags or release artifacts. Historical version tags may be added separately after verifying the original version commits; they do not imply that release artifacts existed at that time.
