# Upload a TMT CMS batch problem

Use this guide to upload an existing [TMT](https://github.com/Task-Management-Tools/tmt-cli)
package with `judge_convention: cms` and `problem_type: batch`. The importer
supports standalone solutions and the default checker.

## 1. Generate the testcases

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

## 2. Verify the package locally

From the same directory:

```bash
tioj verify-problem --format tmt .
```

Verification checks that every testcase expected by the recipe has both files.
If a file is missing, rerun `tmt gen` and check that generation succeeded.
Use `tmt verify verdicts` to run solutions against their expected verdicts.

## 3. Upload to TIOJ

Use an account with administrator permission. To create a new invisible
problem or update an existing problem, respectively:

```bash
tioj upload-problem --format tmt . new
tioj upload-problem --format tmt . 1234
```

Use `--format tps` for a TPS package. The default `--format auto` prefers TPS
when both configured metadata files are present.

See [Uploading problems](uploading-problems.md) for selective updates,
[Path settings](../reference/path-settings.md#tmt-cms-batch-packages) for TMT
paths and limits, and [JSON schemas](../reference/schemas.md) for validation
customization.
