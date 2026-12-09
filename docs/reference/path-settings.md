# Path settings

`path_settings.toml` controls how the tool locates files in a problem directory. The table below shows the TPS defaults. Change it in your own configuration directory, not in the bundled examples.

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

For downloading, testcase and public-sample paths must be relative to the
package, with a fixed directory. Use a single `*` in the filename pattern
to let the exporter generate names. A pattern that already matches the
generated names also works. TPS formal testcase stems must end in `-01`
because the exporter assigns one testcase to each generated testset.

## `[path.auto_upload]`

| Key | Default |
| --- | --- |
| `description` | `statement/description.md` |
| `input` | `statement/input.md` |
| `output` | `statement/output.md` |
| `hints` | `statement/hints.md` |
| `source` | `statement/source.md` |

Keys in this section correspond to fields in `[tioj_instance.auto_upload]`. To add or change a statement field, adjust both mappings. Markdown statements receive the tool's TIOJ-specific text transformations during upload.

## TMT CMS batch packages

Use `--format tps` or `--format tmt` with `verify-problem`, `upload-problem`,
and `update-testcase`. The default, `--format auto`, selects TPS if the
configured TPS metadata file exists. Otherwise, it selects TMT if the
configured TMT metadata file exists. Use an explicit format when a directory
has both files and you want to choose which one to read.

After running `tmt gen` in the TMT package, verify or upload it with:

```bash
tioj verify-problem --format tmt PATH
tioj upload-problem --format tmt PATH new
```

Pass an existing TIOJ problem ID instead of `new` to update a problem. The
TMT metadata is parsed as YAML and checked against a JSON Schema for the
fields this importer consumes. See [TMT schema customization](schemas.md#tmt-problemyaml)
for the optional override.

Only CMS batch packages with standalone solutions and the default checker are
supported. The importer selects the TIOJ `white-diff` comparator when uploading
metadata. It reads testcase suffixes from `problem.yaml` and scores
and testcase memberships from `recipe`, including transitive `@include`
relationships. It publishes a group named `sample` or `samples` as samples
when it is a testset or a zero-point subtask. Provide Markdown files using the
existing statement path settings if you want to upload statement text.

If a TMT package includes `verdicts.yaml`, verification checks the structure
of the solution declarations against the [TMT verdict schema](schemas.md#tmt-verdictsyaml).
The file is optional for uploading generated
testcases. Use `tmt verify verdicts` to check the complete verdict rules and run
solutions.

TMT's memory limit is sent as RSS with VSS disabled. A TMT output limit of
`unlimited` is sent as a finite 1 GiB limit by default, subject to the judge's
own limits. The following optional settings override TMT-specific defaults.

```toml
[path]
tmt_metadata = "problem.yaml"
tmt_recipe = "recipe"
tmt_verdicts = "verdicts.yaml"
tmt_testcases = "testcases"
tmt_unlimited_output_limit = "1 GiB"
```

For TMT downloads, `input_suffix` and `output_suffix` specify the extensions
written into the exported YAML. When reading a TMT package, the extensions
come from its metadata.
