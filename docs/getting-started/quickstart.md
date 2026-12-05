# Quickstart

This walkthrough assumes you have [installed the CLI](installation.md) and [configured your account](configuration.md). Use a test problem on an instance you administer for the upload step.

## 1. Prepare and verify

Point the tool at your local TPS problem directory. The directory must contain the relevant JSON files, `gen/data`, and paired testcase files. See [problem format](../guides/problem-format.md) for a minimal TPS example. For a [TMT CMS batch package](../reference/path-settings.md#tmt-cms-batch-packages), run `tmt gen` and pass `--format tmt` when verifying or uploading.

```bash
tioj verify-problem ./apple
```

Verification checks the local package without contacting TIOJ. Fix any errors before uploading. Warnings do not necessarily prevent an upload.

## 2. Upload

Create a new invisible problem and populate it:

```bash
tioj upload-problem ./apple new
```

Alternatively, update an existing problem by ID:

```bash
tioj upload-problem ./apple 1234
```

!!! warning
    A full upload replaces existing samples, testdata, and subtask definitions. Review the target problem ID and the [upload options](../guides/uploading-problems.md) before proceeding.

## 3. Submit a solution

```bash
tioj submit 1234 ./apple/solution/model.cpp --wait
```

The CLI looks up the available compilers and infers a compiler from the extension if none is specified. It prints the submission URL and, with `--wait`, the final verdict.

Continue with [uploading problems](../guides/uploading-problems.md) and [submitting solutions](../guides/submitting-solutions.md).
