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

Run `tioj init-config` and edit `tmt_metadata.schema` directly in the
configuration directory reported by the command. You can also run it on an
existing configuration directory to add the schema. Existing files are
preserved.

To use a different file, add this optional entry under the existing
`[default]` section of `default_settings.toml`.

```toml
[default]
tmt_metadata_schema = "{CONFIGS_DIR}/my-tmt.schema"
```

An absolute path also works. Without an explicit path, the importer uses
`tmt_metadata.schema` in the configuration directory if present, or the
bundled schema otherwise. The importer's CMS batch, checker, grader, and
testcase restrictions still apply with a custom schema.

## TMT `verdicts.yaml`

Run `tioj init-config` and edit `tmt_verdicts.schema` directly in the
configuration directory. Rerunning the command adds missing files and
preserves existing ones. The schema validates the structure of solution
declarations, including verdict rules and subtask overrides. A generated
package can still be uploaded without `verdicts.yaml`.

To use a different JSON Schema, set `tmt_verdicts_schema` under
`[default]` in `default_settings.toml`.

```toml
[default]
tmt_verdicts_schema = "{CONFIGS_DIR}/my-verdicts.schema"
```

Without an explicit path, the importer uses the schema in the configuration
directory if present, or the bundled schema otherwise. Use
`tmt verify verdicts` to check rule semantics and run solutions.
