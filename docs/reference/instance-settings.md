# TIOJ instance settings

The tool uses TIOJ's HTML interface. Different deployments may expose different endpoints, form field names, or compiler options. Customize instance settings in the selected configuration directory.

## Endpoints

`endpoints_settings.toml` defines paths relative to the configured `tioj_url`.

| Key | Default | Parameters |
| --- | --- | --- |
| `login` | `users/sign_in` | None |
| `create_problem` | `problems/new` | None |
| `problem_json` | `problems/%s.json` | Problem ID |
| `download_testdata` | `testdata/%s?type=%s` | Testcase ID, `input` or `output` |
| `edit_problem` | `problems/%s/edit` | Problem ID |
| `testdata_list` | `problems/%s/testdata` | Problem ID |
| `create_testdata` | `problems/%s/testdata/new` | Problem ID |
| `edit_testdata` | `problems/%s/testdata/%s/edit` | Problem ID, testcase ID |
| `submit_problem` | `problems/%s/submissions/new` | Problem ID |
| `submission` | `submissions/%s` | Submission ID |

Use `%s` placeholders where shown; the tool substitutes the corresponding IDs.

## Form fields and mappings

`tioj_instance_settings.toml` contains form-field names and other instance-specific values:

| Section | Purpose |
| --- | --- |
| `[tioj_instance]` | Sample, testcase, checker, grader, subtask, and submission fields. Nested sample and subtask fields use `%d` for the index; destroy-field patterns are regular expressions. |
| `[tioj_instance.auto_upload]` | Statement field name for each key in `[path.auto_upload]`. |
| `[tioj_instance.auto_parse]` | Maps local metadata keys to TIOJ edit-form names. |
| `[tioj_instance.empty_value]` | Reset values for mapped metadata during `delete-problem`. |
| `[tioj_instance.compiler_alias]` | Alternative compiler spellings. |
| `[tioj_instance.compiler_extension]` | Default compiler names by file extension, without the leading dot. |
| `[tioj_instance.submission_page]` | Verdict, score, waiting marker, testcase-time regex, and submitter identification. |

For example, the default compiler mappings include:

```toml
[tioj_instance.compiler_alias]
cpp = "c++17"
python = "python3"

[tioj_instance.compiler_extension]
cpp = "c++17"
py = "python3"
```

Keep the other existing entries when editing these mappings. Compiler IDs are resolved from the actual submission form; they are not configured as fixed numeric values.

The complete defaults are in the [bundled instance settings](https://github.com/baluteshih/tioj-problem-tools/blob/main/src/tioj_problem_tools/resources/configs.example/tioj_instance_settings.toml). Use a known test problem when validating custom mappings, since incorrect fields can cause updates to fail or affect unintended data.
