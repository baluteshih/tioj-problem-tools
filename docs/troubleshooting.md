# Troubleshooting

| Symptom | Check or action |
| --- | --- |
| `tioj` not found | Check the uv tool executable directory is on PATH, or use `uv run tioj` in a checkout. |
| Configuration incomplete | Run `tioj init-config`; check `CONFIGS_DIR` and `XDG_CONFIG_HOME`. Existing files are not overwritten. |
| Wrong judge or username | Check `tioj whoami` with the intended `CONFIGS_DIR`. |
| Invalid login or missing administrator permission | Verify URL, credentials, and account permissions. |
| Schema validation fails | Check the required keys and types against the [metadata](reference/metadata.md) and [schema](reference/schemas.md) references. |
| Missing matching input/output | Check the configured glob and suffixes and ensure the corresponding file exists. |
| Cannot find a model solution | Check that exactly one solution has the configured `solution_code_verdict`. |
| Unknown compiler | Run `tioj submit <id> --list-compilers`, then check aliases and extensions. |
| Submission wait times out | The submission may already exist; check its URL and judging state. |
| Cannot find a form or page element | Verify your TIOJ version and [instance settings](reference/instance-settings.md). |
| Timeout or HTTP error during upload | Check connectivity and the current remote problem state before retrying. |

If reporting an issue, provide the command, error output, TIOJ version or relevant HTML shape, and a small reproducible example where possible. Remove passwords, cookies and other private data from the report.

[Open an issue on GitHub](https://github.com/baluteshih/tioj-problem-tools/issues).
