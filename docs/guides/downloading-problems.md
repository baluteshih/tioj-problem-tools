# Downloading problems

Download a TIOJ problem to a new directory. The command requires administrator
permission on the source TIOJ instance.

```bash
tioj download 1234 ./apple-tps --format tps
tioj download 1234 ./apple-tmt --format tmt
```

The generated package contains the statement fields, samples, testcases with
answers, and subtask information. It uses the standard layout for the selected
format. Verify the package with the default layout settings, then use the
same format to upload it to a new problem or pass the intended target ID.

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

- Both formats support ordinary batch problems with uniform testcase limits.
- TMT CMS exports require the `white-diff` comparator, a positive RSS limit
  and no active VSS limit, positive output limits representable in whole MiB,
  integer subtask scores, and subtask coverage of every formal testcase.
- Special judges, graders, multi-stage evaluation, compiler restrictions and
  other unsupported evaluation settings produce an error. The command also
  reports limits or subtask descriptions that cannot be represented in the
  selected format.

The downloader reads the problem JSON and the administrator edit form and uses
the site's testcase attachment endpoint. If a compatible instance uses different
URLs, set `problem_json` (one problem ID placeholder) and `download_testdata`
(testcase ID and input/output placeholders) under `[endpoints]`.

The destination must be absent and its parent must exist. A failed download
does not leave a partial package at the destination.
