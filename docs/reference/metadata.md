# Problem metadata

The following table is generated from the bundled `metadata.schema`. A dash means that the schema does not declare a default or listed constraint. Validation occurs before the tool applies schema defaults to the in-memory metadata.

<!-- BEGIN GENERATED_METADATA -->

| Field | Type | Required | Default | Allowed values / constraints |
| --- | --- | --- | --- | --- |
| `code` | string | Yes | — | — |
| `type` | string | No | `"Batch"` | `"Batch"`, `"Communication"`, `"OutputOnly"`, `"TwoSteps"` |
| `time_limit` | number | No | `1` | — |
| `memory_limit` | number | No | `64` | — |
| `rss_limit` | number | No | — | — |
| `output_limit` | number | No | `64` | — |
| `has_checker` | boolean | No | `false` | — |
| `has_grader` | boolean | No | `false` | — |
| `use_public_sample` | boolean | No | — | — |
| `title` | string | No | `""` | — |
| `tag_list` | string | No | `""` | — |
| `solution_tag_list` | string | No | `""` | — |
| `visible_state` | string | No | — | `"public"`, `"contest"`, `"invisible"` |
| `discussion_visibility` | string | No | — | `"disabled"`, `"readonly"`, `"enabled"` |
| `specjudge_type` | string | No | `"none"` | `"none"`, `"old"`, `"new"` |
| `interlib_type` | string | No | `"none"` | `"none"`, `"header"` |
| `num_processes` | integer | No | `1` | — |
| `specjudge_compiler_id` | integer | No | `1` | — |
| `judge_between_stages` | integer | No | `0` | — |
| `strict_mode` | integer | No | `0` | — |
| `verdict_ignore_td_list` | string | No | `""` | — |
| `tioj_source_problem_id` | string | No | — | — |
| `banned_compiler_ids` | array | No | — | Items: integer |
| `testcase_limits` | object | No | — | — |
| `tioj_problem_id` | string | No | — | — |

<!-- END GENERATED_METADATA -->

## Additional behavior

- `code` identifies the local problem; it is also used for the grader header name.
- `type` controls testcase naming in the TPS parser. The default is `Batch`.
- `time_limit` is expressed in seconds. `memory_limit`, `rss_limit`, and `output_limit` are expressed in MiB and converted to the units used by TIOJ.
- `has_checker: true` selects the old special judge when `specjudge_type` is `none`.
- `has_grader: true` selects header-based interlib and chooses public samples unless `use_public_sample` is specified.
- `use_public_sample` is optional rather than defaulting to `false`. When omitted, the sample source depends on `has_grader`.
- `tioj_problem_id` supplies the target ID when it is omitted from an upload or testcase-update command.

Only the fields mapped in `[tioj_instance.auto_parse]` are sent as metadata form values. See [instance settings](instance-settings.md) for customization.
