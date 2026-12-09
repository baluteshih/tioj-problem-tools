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

`solutions.json` must contain exactly one solution with the configured model-solution verdict (by default `model_solution`). For example:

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

The importer supports [TMT](https://github.com/Task-Management-Tools/tmt-cli)
packages with `judge_convention: cms` and `problem_type: batch`. The importer
supports standalone solutions and the default checker.

### Layout and generation

A typical generated package has this layout:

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

From the TMT problem directory, run:

```bash
tmt gen
```

The importer reads `problem.yaml` for metadata and testcase extensions,
`recipe` for subtask scores and testcase membership, and `testcases/` for
the generated input and answer files. It uses `verdicts.yaml` when present
to validate solution declarations. You can supply Markdown statement fields
under `statement/` using the configured paths, such as
`statement/description.md`, `statement/input.md`, and `statement/output.md`.

For example, a recipe can define a zero-point sample and reuse testcases
across scored subtasks:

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

Here the manual inputs belong in `generator/manual/`. The importer publishes
the zero-point `sample` group as a sample. The `full` subtask inherits the
cases from `small`, including the sample. Each testcase is uploaded once.

### Verify and upload

From the same directory:

```bash
tioj verify-problem --format tmt .
```

Verification checks that every testcase expected by the recipe has both files.
If a file is missing, rerun `tmt gen` and check that generation succeeded.
Use `tmt verify verdicts` to run solutions against their expected verdicts.

Use an account with administrator permission. To create a new invisible
problem or update an existing problem, respectively:

```bash
tioj upload-problem --format tmt . new
tioj upload-problem --format tmt . 1234
```

See [Uploading problems](uploading-problems.md) for selective updates,
[Path settings](../reference/path-settings.md#tmt-cms-batch-packages) for TMT
paths and limits, and [JSON schemas](../reference/schemas.md) for validation
customization.
