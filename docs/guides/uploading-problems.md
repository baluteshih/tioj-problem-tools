# Uploading problems

Before uploading, run `tioj verify-problem <directory>`. Uploading requires administrator permission and uses the TIOJ account selected in configuration.

See [Problem format](problem-format.md) for generation and verification examples
for both TPS and TMT CMS batch packages.

To copy an existing problem to a local package first, see [Downloading problems](downloading-problems.md).

## Choose the target

```bash
tioj upload-problem ./apple new   # Create a new invisible problem.
tioj upload-problem ./apple 1234  # Update an existing problem.
```

For TPS packages, you can omit the problem ID when `problem.json` provides
`tioj_problem_id` as a string. For TMT packages, pass `new` or a numeric ID.

## Choose what to upload

By default all parts are updated: metadata and statements, samples, checker and grader (when configured), testdata, and subtasks.

Use positive update options to upload **only** the named parts:

```bash
tioj upload-problem ./apple 1234 --update-metadata --update-sample
```

Use negative options to upload everything **except** the named parts:

```bash
tioj upload-problem ./apple 1234 --no-update-testdata
```

Do not mix positive and negative update flags in the same invocation. See the [CLI reference](../reference/cli.md) for all options.

!!! warning
    Updating samples, testdata, or subtasks clears the existing corresponding data before replacing it. A failed upload can leave the remote problem partially updated. Skipping testdata does not necessarily skip subtask updates.

Missing statement files normally preserve the existing field. To explicitly clear missing statement fields when uploading metadata:

```bash
tioj upload-problem ./apple 1234 --update-metadata --clear-missing-statements
```

## Update testcases without replacing the entire testdata list

```bash
tioj update-testcase ./apple 1234
```

Existing testcases are matched by filename, and missing testcases are uploaded. When changing only limits for existing files, use `--no-update-file`. A missing testcase still has to be created with its input and output files.

Checker and grader sources are read from the configured paths. By default, `#include "testlib.h"` is expanded using the bundled header before upload.
