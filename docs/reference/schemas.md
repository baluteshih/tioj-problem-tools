# Other JSON schemas

These tables come from the bundled JSON schemas. The schemas validate the JSON structure; the tool also performs additional checks when building the local problem representation.

## `subtasks.json` root

<!-- BEGIN GENERATED_SUBTASKS -->

| Field | Type | Required | Default | Allowed values / constraints |
| --- | --- | --- | --- | --- |
| `global_validators` | array | No | `[]` | Items: string |
| `subtask_sensitive_validators` | array | No | `[]` | Items: string |
| `subtasks` | object | Yes | — | — |

<!-- END GENERATED_SUBTASKS -->

## Each entry in `subtasks`

The keys inside `subtasks` are subtask names, matching the `@subtask` names in `gen/data`.

<!-- BEGIN GENERATED_SUBTASK -->

| Field | Type | Required | Default | Allowed values / constraints |
| --- | --- | --- | --- | --- |
| `index` | integer | Yes | — | Minimum 0 |
| `score` | number | Yes | — | — |
| `text` | string | No | `""` | — |
| `validators` | array | No | `[]` | Items: string |

<!-- END GENERATED_SUBTASK -->

Indices must be distinct; the parser uses the `gen/data` inclusion mapping when associating subtask definitions with testcase IDs on TIOJ. Defaults for the root and each subtask are filled in memory.

## `solutions.json`

The outer object maps solution filenames to metadata. Each entry has the following properties:

<!-- BEGIN GENERATED_SOLUTION -->

| Field | Type | Required | Default | Allowed values / constraints |
| --- | --- | --- | --- | --- |
| `verdict` | string | Yes | — | — |

<!-- END GENERATED_SOLUTION -->

The tool requires exactly one entry whose verdict matches `solution_code_verdict` in `default_settings.toml`. By default this value is `model_solution`.

See [problem format](../guides/problem-format.md) for complete examples. Custom schemas are read from the paths in `default_settings.toml`.

## TMT `problem.yaml`

TMT uses a bundled JSON Schema by default. To replace it, save a custom JSON
Schema in your configuration directory and add this entry under the existing
`[default]` section of `default_settings.toml`.

```toml
[default]
tmt_metadata_schema = "{CONFIGS_DIR}/tmt_metadata.schema"
```

Use the bundled `src/tioj_problem_tools/resources/tmt_metadata.schema` as a
starting point. You can also specify an absolute path. Remove the setting to
restore the bundled schema. The importer's CMS batch, checker, grader, and
testcase restrictions still apply with a custom schema.
