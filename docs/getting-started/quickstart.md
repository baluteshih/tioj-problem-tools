# Quickstart

This walkthrough assumes you have [installed the CLI](installation.md) and [configured your account](configuration.md). Use a test problem on an instance you administer for the upload step.

## 1. Prepare and verify

Prepare a local problem package and generate its testcases using the relevant
tools. See [Problem format](../guides/problem-format.md) for the TPS and TMT CMS
batch layouts. The commands below use format detection. You can pass
`--format tps` or `--format tmt` to select a format explicitly.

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
