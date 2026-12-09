# Downloading problems

Download a TIOJ problem to a new directory. The command requires administrator
permission on the source TIOJ instance.

```bash
tioj download 1234 ./apple-tps --format tps
tioj download 1234 ./apple-tmt --format tmt
```

The generated package contains the statement fields, samples, testcases with
answers, and subtask information. It follows [path settings](../reference/path-settings.md)
for metadata, testcase and sample paths, suffixes, statements, and judge files.
Use the same configuration and format to verify the package, then upload it
to a new problem or pass the intended target ID.

```bash
tioj verify-problem --format tmt ./apple-tmt
tioj upload-problem --format tmt ./apple-tmt new
```

Copies contain generated testcases and the inputs referenced by the exported
recipe. To regenerate answers or develop the problem, supply any missing
reference solutions, validators, and other original authoring files
separately. Public samples stay separate from judged testcases. The TMT
package records this choice in `extra.tioj_problem_tools.use_public_sample`.

## Supported problems

### TPS

TPS downloads preserve TIOJ's old and new special judges, header-based
interactive libraries, execution stage counts, compiler settings, and
per-testcase limits. The exported `problem.json` records the TIOJ-specific
settings used when uploading the package again. When uploading a copy as a
different problem, the tool adjusts references to the original
`libNNNN.h` filename to use the target problem ID.

Compiler IDs are local to each TIOJ instance. Before uploading to a different
instance, check the exported `specjudge_compiler_id` and `banned_compiler_ids`
against the target. The checker source, header, and implementation are the
versions stored on TIOJ; add any original authoring files separately.

### TMT CMS batch

TMT exports support ordinary batch problems with uniform testcase limits.
They require the `white-diff` comparator, a positive RSS limit and no active
VSS limit, positive output limits representable in whole MiB, integer
subtask scores, and subtask coverage of every formal testcase. Special
judges, interactive libraries, multi-stage evaluation, and other TIOJ-specific
evaluation settings are rejected when exporting as TMT.

The downloader reads the problem JSON and the administrator edit form and uses
the site's testcase attachment endpoint. If a compatible instance uses different
URLs, set `problem_json` (one problem ID placeholder) and `download_testdata`
(testcase ID and input/output placeholders) under `[endpoints]`.

The destination must be absent and its parent must exist. A failed download
does not leave a partial package at the destination.
