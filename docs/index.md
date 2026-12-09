# TIOJ Problem Tools

Prepare [Task Preparation System (TPS)](https://github.com/ioi-2017/tps) and TMT CMS batch problem packages and work with [TIOJ](https://github.com/TIOJ-INFOR-Online-Judge/tioj) from your terminal.

TIOJ Problem Tools verifies local problem data, uploads statements and testcases, submits solutions, and helps problem setters manage existing problems. It uses the TIOJ web interface and configurable field mappings rather than requiring a separate server-side API.

## Start here

- [Install the CLI](getting-started/installation.md) using uv.
- [Initialize configuration](getting-started/configuration.md) for your judge account.
- [Follow the quickstart](getting-started/quickstart.md) to verify and upload a problem.

## Explore the documentation

| Section | Find out how to… |
| --- | --- |
| [Problem format](guides/problem-format.md) | Arrange your TPS directory, metadata, samples and generated testcases. |
| [TMT CMS batch problems](guides/tmt-problems.md) | Generate, verify, and upload a TMT package with subtasks. |
| [Uploading problems](guides/uploading-problems.md) | Upload a complete problem or update only selected parts. |
| [Submitting solutions](guides/submitting-solutions.md) | Select a compiler and wait for a verdict. |
| [Managing problems](guides/managing-problems.md) | Change tags or metadata and reset a problem. |
| [CLI reference](reference/cli.md) | Look up every command and option. |
| [Contributing](development/contributing.md) | Develop, test, and review changes. |
| [Troubleshooting](troubleshooting.md) | Diagnose configuration, validation, and connection failures. |

Verification works offline. Commands that interact with TIOJ need a configured account; problem-management commands require administrator permission.
