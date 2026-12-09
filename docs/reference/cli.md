# Command-line reference

This page is generated automatically from the installed Typer application. It includes all registered commands and their help records, positional arguments, options, and defaults. `null` indicates an omitted value; a dash indicates no displayed default. Nothing is run against a judge during generation.

For usage scenarios, start with the [quickstart](../getting-started/quickstart.md) or the [upload guide](../guides/uploading-problems.md).

<!-- BEGIN GENERATED_CLI -->

## `tioj`

```text
Usage: tioj [OPTIONS] COMMAND [ARGS]...
```

Prepare TPS and TMT CMS batch problems and work with TIOJ.

| Parameter | Required | Default | Description |
| --- | --- | --- | --- |
| `--version` | No | `false` | Show the installed version and exit. |
| `--install-completion` | No | `null` | Install completion for the current shell. |
| `--show-completion` | No | `null` | Show completion for the current shell, to copy it or customize the installation. |
| `--help` | No | — | Show this message and exit. |

## `tioj init-config`

```text
Usage: tioj init-config [OPTIONS]
```

Copy the bundled example configuration without overwriting existing files.

| Parameter | Required | Default | Description |
| --- | --- | --- | --- |
| `--help` | No | — | Show this message and exit. |

## `tioj whoami`

```text
Usage: tioj whoami [OPTIONS]
```

To test whether user can successfully login to TIOJ.

| Parameter | Required | Default | Description |
| --- | --- | --- | --- |
| `--help` | No | — | Show this message and exit. |

## `tioj isadmin`

```text
Usage: tioj isadmin [OPTIONS]
```

To verify whether the account has admin permission.

| Parameter | Required | Default | Description |
| --- | --- | --- | --- |
| `--help` | No | — | Show this message and exit. |

## `tioj create-empty-problem`

```text
Usage: tioj create-empty-problem [OPTIONS] [number]
```

Create one or more empty problem(s) on TIOJ. Need admin permission.

| Parameter | Required | Default | Description |
| --- | --- | --- | --- |
| `number <int>` | No | `1` | The number of created empty problem(s). [default: 1] |
| `--help` | No | — | Show this message and exit. |

## `tioj delete-problem`

```text
Usage: tioj delete-problem [OPTIONS] {problem_id}
```

Remove all the content of a TIOJ problem while keeping the problem id, which resets it to an empty problem. Need admin permission.

| Parameter | Required | Default | Description |
| --- | --- | --- | --- |
| `problem_id <str>` | Yes | — | The TIOJ problem id. [required] |
| `-y, --yes` | No | `false` | Skip the confirmation prompt. |
| `--help` | No | — | Show this message and exit. |

## `tioj delete-submission`

```text
Usage: tioj delete-submission [OPTIONS] {submission_id}
```

Delete a submission from TIOJ. Need admin permission.

| Parameter | Required | Default | Description |
| --- | --- | --- | --- |
| `submission_id <str>` | Yes | — | The TIOJ submission id. [required] |
| `--check-submitter / --no-check-submitter` | No | `true` | Refuse to delete a submission that was made by an account other than the one logged in. --no-check-submitter deletes it anyway. [default: check-submitter] |
| `-y, --yes` | No | `false` | Skip the confirmation prompt. |
| `--help` | No | — | Show this message and exit. |

## `tioj download`

```text
Usage: tioj download [OPTIONS] {problem_id} {prob_dir}
```

Download an ordinary TIOJ batch problem. Requires admin permission.

| Parameter | Required | Default | Description |
| --- | --- | --- | --- |
| `problem_id <str>` | Yes | — | TIOJ problem ID. [required] |
| `prob_dir <path>` | Yes | — | New directory for the downloaded package. [required] |
| `--format <tps\|tmt>` | Yes | — | Output package format. [required] |
| `--help` | No | — | Show this message and exit. |

## `tioj upload-problem`

```text
Usage: tioj upload-problem [OPTIONS] {prob_dir} [problem_id]
```

Upload a TPS or TMT CMS batch problem directory to TIOJ. Need admin permission.

Every part is uploaded by default. Passing --update-* uploads only the mentioned parts,
while passing --no-update-* uploads everything but the mentioned parts. Mixing the two
styles is an error.

| Parameter | Required | Default | Description |
| --- | --- | --- | --- |
| `prob_dir <dir>` | Yes | — | Path to a TPS or TMT CMS batch problem directory. [required] |
| `problem_id <str>` | No | `""` | The corresponding TIOJ problem id. Leave blank if you want to use 'tioj_problem_id' in problem.json; Use 'new' to upload the problem to a new empty problem. |
| `--format <auto\|tps\|tmt>` | No | `"auto"` | Problem package format. Auto prefers TPS metadata when both are present. [default: auto] |
| `--update-metadata / --no-update-metadata` | No | `null` | Update the problem metadata and statements. |
| `--update-sample / --no-update-sample` | No | `null` | Update the sample testcases. |
| `--update-checker / --no-update-checker` | No | `null` | Update the checker. |
| `--update-grader / --no-update-grader` | No | `null` | Update the header and grader. |
| `--update-testdata / --no-update-testdata` | No | `null` | Update the testcases. --no-update-testdata will give an effective speed up when you don't want to update testcases. |
| `--update-subtasks-data / --no-update-subtasks-data` | No | `null` | Update the subtasks' data. |
| `--clear-missing-statements` | No | `false` | Clear a statement field on TIOJ when the problem directory has no file for it, instead of leaving whatever TIOJ already holds there. |
| `--help` | No | — | Show this message and exit. |

## `tioj verify-problem`

```text
Usage: tioj verify-problem [OPTIONS] {prob_dir}
```

Verify a TPS or TMT CMS batch directory before uploading to TIOJ.

| Parameter | Required | Default | Description |
| --- | --- | --- | --- |
| `prob_dir <dir>` | Yes | — | Path to a TPS or TMT CMS batch problem directory. [required] |
| `--format <auto\|tps\|tmt>` | No | `"auto"` | Problem package format. Auto prefers TPS metadata when both are present. [default: auto] |
| `--help` | No | — | Show this message and exit. |

## `tioj update-testcase`

```text
Usage: tioj update-testcase [OPTIONS] {prob_dir} [problem_id]
```

Update the testcase of a problem only. Need admin permission.

| Parameter | Required | Default | Description |
| --- | --- | --- | --- |
| `prob_dir <dir>` | Yes | — | Path to a TPS or TMT CMS batch problem directory. [required] |
| `problem_id <str>` | No | `""` | The corresponding TIOJ problem id. Leave blank if you want to use 'tioj_problem_id' in problem.json. |
| `--format <auto\|tps\|tmt>` | No | `"auto"` | Problem package format. Auto prefers TPS metadata when both are present. [default: auto] |
| `--update-file / --no-update-file` | No | `true` | Whether you want to update the input and output file. You can turn on --no-update-file to speed up if you only need to update the metadata (e.g., time limit) of the testcases. [default: update-file] |
| `--help` | No | — | Show this message and exit. |

## `tioj update-metadata`

```text
Usage: tioj update-metadata [OPTIONS] {problem_id} {attribute} {content}
```

Update a metadata attribute of a problem only. Need admin permission.

| Parameter | Required | Default | Description |
| --- | --- | --- | --- |
| `problem_id <str>` | Yes | — | The TIOJ problem id. [required] |
| `attribute <str>` | Yes | — | The attribute name, which must be listed in 'tioj_instance.auto_parse' of the file 'tioj_instance_settings.toml' to match the corresponding attribute on TIOJ. [required] |
| `content <str>` | Yes | — | The content of the metadata. It will fail if the input is not valid for TIOJ. You can see 'metadata.schema' to learn valid inputs. [required] |
| `--help` | No | — | Show this message and exit. |

## `tioj update-tag`

```text
Usage: tioj update-tag [OPTIONS] {problem_id} [tags]...
```

Update the tags of a problem. The tags already on TIOJ are kept unless --remove or --clear says otherwise. Need admin permission.

| Parameter | Required | Default | Description |
| --- | --- | --- | --- |
| `problem_id <str>` | Yes | — | The TIOJ problem id. [required] |
| `tags... <list[str]>` | No | `null` | The tags to work on. A single argument may hold several of them separated by commas. |
| `-r, --remove` | No | `false` | Remove the given tags instead of adding them. |
| `--clear` | No | `false` | Drop the existing tags first. On its own it empties the list, together with tags it replaces them. |
| `-s, --solution` | No | `false` | Work on the solution tags instead of the ones shown to everyone. |
| `--help` | No | — | Show this message and exit. |

## `tioj submit`

```text
Usage: tioj submit [OPTIONS] {problem_id} [path]
```

Submit local program to TIOJ problem "problem_id".

| Parameter | Required | Default | Description |
| --- | --- | --- | --- |
| `problem_id <str>` | Yes | — | The TIOJ problem id. [required] |
| `path <str>` | No | `null` | The path to your program source. Not needed with --list-compilers. |
| `--compiler <str>` | No | `null` | The compiler, named the way TIOJ names it, for example "c++17" or "python3". Defaults to the one configured for the source file's extension. Use --list-compilers to see what the problem accepts. |
| `--list-compilers` | No | `false` | Print the compilers the problem accepts and exit, instead of submitting anything. |
| `--wait` | No | `false` | Wait for the submission to be judged and report its verdict. |
| `--max-time` | No | `false` | With --wait, also report the largest time the submission spent on one testcase, which is the one to compare against the time limit. |
| `--wait-timeout <int range>` | No | `300` | How many seconds --wait gives up after. Zero waits for as long as it takes. [default: 300; x>=0] |
| `--replacement <str>` | No | `""` | Replace keyword(s) to specific string(s). Doesn't support ':', ',', and whitespace in keywords or strings. Format: keyword1:string1,keyword2:string2,... |
| `--help` | No | — | Show this message and exit. |

<!-- END GENERATED_CLI -->
