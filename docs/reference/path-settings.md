# Path settings

`path_settings.toml` describes the relative paths within a TPS-style problem directory. Change it in your own configuration directory, not in the bundled examples.

## `[path]`

| Key | Default | Purpose |
| --- | --- | --- |
| `metadata` | `problem.json` | Metadata JSON. |
| `solutions` | `solutions.json` | Solution metadata. |
| `subtasks` | `subtasks.json` | Subtask definitions. |
| `input_suffix` | `.in` | Input filename suffix. |
| `output_suffix` | `.out` | Output filename suffix. |
| `gen_file` | `gen/data` | TPS testcase mapping. |
| `testdata` | `tests/*` | Testcase filename glob before adding suffix. |
| `sample` | `tests/0-*` | Regular sample filename glob. |
| `public_sample` | `public/examples/*` | Public sample filename glob. |
| `checker` | `checker/checker.cpp` | Checker source. |
| `header` | `grader/cpp/%s.h` | Grader header; `%s` is the problem code. |
| `grader` | `grader/cpp/grader.cpp` | Grader implementation. |
| `code` | `solution` | Default solution directory convention. |

The sample and testdata globs are independent. The CLI appends the input and output suffixes and checks that each discovered file has its partner. Globs use Python's `glob` syntax, not regular expressions.

## `[path.auto_upload]`

| Key | Default |
| --- | --- |
| `description` | `statement/description.md` |
| `input` | `statement/input.md` |
| `output` | `statement/output.md` |
| `hints` | `statement/hints.md` |
| `source` | `statement/source.md` |

Keys in this section correspond to fields in `[tioj_instance.auto_upload]`. To add or change a statement field, adjust both mappings. Markdown statements receive the tool's TIOJ-specific text transformations during upload.
