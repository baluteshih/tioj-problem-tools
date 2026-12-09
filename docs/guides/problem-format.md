# Problem format

This page describes the TPS package layout. For TMT, see [Upload a TMT CMS batch problem](tmt-problems.md). Use [path settings](../reference/path-settings.md) to customize the default paths below.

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

## Metadata and solutions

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

## Subtasks and testdata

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

## Samples and statements

By default, samples match `tests/0-*`. Tasks with `has_grader: true` instead use `public/examples/*`. Set `use_public_sample` explicitly to override this choice without changing the testcase directory.

The default statement fields are `description.md`, `input.md`, `output.md`, `hints.md`, and `source.md`. Missing statement files are left unchanged on TIOJ unless you opt in to clearing them during upload.
