# Problem format

Choose the section that matches the package you already have.

| Package | Metadata | Testcase and subtask sources | CLI option |
| --- | --- | --- | --- |
| [TPS](#tps) | `problem.json` | `tests/`, `gen/data`, and `subtasks.json` | `--format tps` |
| [TMT CMS batch](#tmt-cms-batch) | `problem.yaml` | `testcases/` and `recipe` | `--format tmt` |

You can also use the default `--format auto`. It selects TPS when both
configured metadata files are present. Use [Path settings](../reference/path-settings.md)
to customize the default paths.

## TPS

### Layout

```text
apple/
├── problem.json
├── solutions.json
├── subtasks.json
├── gen/data
├── statement/
│   └── description.md
├── solution/model.cpp
├── tests/
│   ├── 0-01.in
│   ├── 0-01.out
│   ├── 1-01.in
│   └── 1-01.out
└── public/examples/
    ├── 01.in
    └── 01.out
```

The optional `public/examples/` directory is used when the problem selects public samples. Checker and grader files are needed when their respective upload features are enabled.

### Metadata and solutions

`problem.json` is validated against `metadata.schema`. At minimum it requires `code`. Common fields include `title`, `time_limit` (seconds), `memory_limit` (MiB), and `type`.

```json
{
  "code": "apple",
  "title": "Apple",
  "type": "Batch",
  "time_limit": 1,
  "memory_limit": 64
}
```

If present, `solutions.json` must contain exactly one solution with the configured model-solution verdict (by default `model_solution`). For example:

```json
{
  "model.cpp": {"verdict": "model_solution"}
}
```

See the [metadata reference](../reference/metadata.md) and [other JSON schemas](../reference/schemas.md).

### Subtasks and testdata

Set subtask indices and scores in `subtasks.json`:

```json
{
  "subtasks": {
    "samples": {"index": 0, "score": 0},
    "full": {"index": 1, "score": 100}
  }
}
```

The `gen/data` file uses TPS directives to define testsets and subtasks and their inclusion relationships:

```text
@subtask samples
gen 1
@subtask full
@include samples
gen 2
```

This example describes two generated testcases, named `0-01` and `1-01` for a Batch task. An `@include` refers to a previously defined testset or subtask. OutputOnly tasks instead use globally numbered testcase names (`01`, `02`, …).

Run the appropriate TPS generation tools before uploading; TIOJ Problem Tools reads generated files, not the generator commands themselves. Matched `.in` and `.out` files are required.

### Samples and statements

By default, samples match `tests/0-*`. Tasks with `has_grader: true` instead use `public/examples/*`. Set `use_public_sample` explicitly to override this choice without changing the testcase directory.

The default statement fields are `description.md`, `input.md`, `output.md`, `hints.md`, and `source.md`. Missing statement files are left unchanged on TIOJ unless you opt in to clearing them during upload.

### Verify and upload

From the TPS problem directory, verify locally and then create a new TIOJ problem:

```bash
tioj verify-problem --format tps .
tioj upload-problem --format tps . new
```

Pass an existing numeric ID in place of `new` to update a problem.

## TMT CMS batch

### Layout

The importer supports standalone [TMT](https://github.com/Task-Management-Tools/tmt-cli)
CMS batch problems with the default checker.

```text
apple/
├── problem.yaml
├── recipe
├── verdicts.yaml
├── statement/description.md
├── solutions/model.py
└── testcases/
    ├── 1-sample-1.in
    ├── 1-sample-1.ans
    ├── 2-small-1.in
    ├── 2-small-1.ans
    ├── 3-full-1.in
    └── 3-full-1.ans
```

### Metadata and solutions

`problem.yaml` defines the problem metadata, resource limits, and testcase
extensions. It is validated against `tmt_metadata.schema`. For example:

```yaml
title: Apple
short_name: apple
judge_convention: cms
problem_type: batch
input_extension: .in
output_extension: .ans
tmt_version: 0.1.0
validator:
  type: default
solution:
  type: default
  time_limit: 1 s
  memory_limit: 128 MiB
  output_limit: 8 MiB
answer_generation:
  type: solution
  filename: model.py
checker:
  type: default
```

The optional `verdicts.yaml` lists expected verdicts for files in `solutions/`.
The importer validates these declarations against `tmt_verdicts.schema`.

```yaml
- filename: model.py
  verdict: accepted
```

See [JSON schemas](../reference/schemas.md) for validation customization.

### Subtasks and testdata

Set subtask scores and testcase membership in `recipe`. For example:

```text
@subtask sample 0
manual sample.in

@subtask small 30
@include sample
manual small.in

@subtask full 70
@include small
manual full.in
```

Put the manual inputs in `generator/manual/`. The `full` subtask inherits
the cases from `small`, including the sample. Each testcase is uploaded once.
Run `tmt gen` from the problem directory to generate the input and answer
pairs under `testcases/`.

### Samples and statements

A testset or zero-point subtask named `sample` or `samples` supplies the
published samples. Write Markdown statement fields under `statement/`, such
as `description.md`, `input.md`, and `output.md`. Missing statement files
are left unchanged on TIOJ unless you opt in to clearing them during upload.

### Verify and upload

From the TMT problem directory, verify locally and then create a new TIOJ problem:

```bash
tioj verify-problem --format tmt .
tioj upload-problem --format tmt . new
```

Pass an existing numeric ID in place of `new` to update a problem. If
verification reports a missing testcase file, rerun `tmt gen` and check
that generation succeeded. Use `tmt verify verdicts` to run solutions
against their expected verdicts.

See [Uploading problems](uploading-problems.md) for selective updates and
[Path settings](../reference/path-settings.md#tmt-cms-batch-packages) for TMT
paths and limits.
