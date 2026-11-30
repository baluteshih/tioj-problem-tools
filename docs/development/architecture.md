# Architecture

TIOJ Problem Tools uses a standard Python `src` layout. The distribution is `tioj-problem-tools`, the import package is `tioj_problem_tools`, and the executable is `tioj`.

| Module | Responsibility |
| --- | --- |
| `cli.py` | Typer commands, argument handling, confirmation, and CLI error presentation. |
| `config.py`, `env.py` | Configuration initialization, location resolution, and packaged resources. |
| `session.py` | Open and authenticate a TIOJ session; enforce administrator access where required. |
| `client.py` | HTTP requests, HTML forms, authentication and page parsing. |
| `problem_handler/` | Local problem validation, testcase handling, and problem operations. |
| `tps_parser.py` | Parse `gen/data` and construct subtask/testcase mappings. |
| `submit.py` | Compiler resolution, solution submissions, verdict polling and testcase timing. |
| `helper.py`, `exceptions.py` | Shared file/resource utilities and expected application errors. |
| `resources/` | Example configuration, schemas, and the bundled `testlib.h`. |

CLI functions obtain a configured session and delegate to operation modules. Expected failures raise `TIOJError`, which the CLI translates into a readable message and exit code. HTTP sessions and file handles are closed after their operations.

Local validation is independent of authentication. TIOJ interactions are implemented through configurable HTML mappings, so compatibility with a custom instance may require updated settings and representative test fixtures.

See [testing](testing.md) for conventions around offline regression coverage.
