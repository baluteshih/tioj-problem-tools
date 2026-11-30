# Command-line reference

This page is generated automatically from the installed Typer application. It includes all registered commands and their actual help, positional arguments, options, and defaults. Nothing is run against a judge during generation.

For usage scenarios, start with the [quickstart](../getting-started/quickstart.md) or the [upload guide](../guides/uploading-problems.md).

<!-- BEGIN GENERATED_CLI -->

## `tioj`

```text
Usage: tioj [OPTIONS] COMMAND [ARGS]...

╭─ Options ────────────────────────────────────────────────────────────────────────────────────────╮
│ --install-completion        <bool>  Install completion for the current shell.                    │
│ --show-completion           <bool>  Show completion for the current shell, to copy it or         │
│                                     customize the installation.                                  │
│ --help                      <bool>  Show this message and exit.                                  │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
╭─ Commands ───────────────────────────────────────────────────────────────────────────────────────╮
│ init-config           Copy the bundled example configuration without overwriting existing files. │
│ whoami                To test whether user can successfully login to TIOJ.                       │
│ isadmin               To verify whether the account has admin permission.                        │
│ create-empty-problem  Create one or more empty problem(s) on TIOJ. Need admin permission.        │
│ delete-problem        Remove all the content of a TIOJ problem while keeping the problem id,     │
│                       which resets it to an empty problem. Need admin permission.                │
│ delete-submission     Delete a submission from TIOJ. Need admin permission.                      │
│ upload-problem        Upload a problem directory in tps format to TIOJ. Need admin permission.   │
│ verify-problem        Verify that a problem directory has a valid tps format, which is ready to  │
│                       be uploaded to TIOJ.                                                       │
│ update-testcase       Update the testcase of a problem only. Need admin permission.              │
│ update-metadata       Update a metadata attribute of a problem only. Need admin permission.      │
│ update-tag            Update the tags of a problem. The tags already on TIOJ are kept unless     │
│                       --remove or --clear says otherwise. Need admin permission.                 │
│ submit                Submit local program to TIOJ problem "problem_id".                         │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## `tioj init-config`

```text
Usage: tioj init-config [OPTIONS]

 Copy the bundled example configuration without overwriting existing files.

╭─ Options ────────────────────────────────────────────────────────────────────────────────────────╮
│ --help        <bool>  Show this message and exit.                                                │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## `tioj whoami`

```text
Usage: tioj whoami [OPTIONS]

 To test whether user can successfully login to TIOJ.

╭─ Options ────────────────────────────────────────────────────────────────────────────────────────╮
│ --help        <bool>  Show this message and exit.                                                │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## `tioj isadmin`

```text
Usage: tioj isadmin [OPTIONS]

 To verify whether the account has admin permission.

╭─ Options ────────────────────────────────────────────────────────────────────────────────────────╮
│ --help        <bool>  Show this message and exit.                                                │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## `tioj create-empty-problem`

```text
Usage: tioj create-empty-problem [OPTIONS] [number]

 Create one or more empty problem(s) on TIOJ. Need admin permission.

╭─ Arguments ──────────────────────────────────────────────────────────────────────────────────────╮
│   number      <int>  The number of created empty problem(s). [default: 1]                        │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
╭─ Options ────────────────────────────────────────────────────────────────────────────────────────╮
│ --help        <bool>  Show this message and exit.                                                │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## `tioj delete-problem`

```text
Usage: tioj delete-problem [OPTIONS] {problem_id}

 Remove all the content of a TIOJ problem while keeping the problem id, which resets it to an empty
 problem. Need admin permission.

╭─ Arguments ──────────────────────────────────────────────────────────────────────────────────────╮
│ *    problem_id      <str>  The TIOJ problem id. [required]                                      │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
╭─ Options ────────────────────────────────────────────────────────────────────────────────────────╮
│ --yes   -y      <bool>  Skip the confirmation prompt.                                            │
│ --help          <bool>  Show this message and exit.                                              │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## `tioj delete-submission`

```text
Usage: tioj delete-submission [OPTIONS] {submission_id}

 Delete a submission from TIOJ. Need admin permission.

╭─ Arguments ──────────────────────────────────────────────────────────────────────────────────────╮
│ *    submission_id      <str>  The TIOJ submission id. [required]                                │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
╭─ Options ────────────────────────────────────────────────────────────────────────────────────────╮
│ --check-submitter      --no-check-submitter    <bool>  Refuse to delete a submission that was    │
│                                                        made by an account other than the one     │
│                                                        logged in. --no-check-submitter deletes   │
│                                                        it anyway.                                │
│                                                        [default: check-submitter]                │
│ --yes              -y                          <bool>  Skip the confirmation prompt.             │
│ --help                                         <bool>  Show this message and exit.               │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## `tioj upload-problem`

```text
Usage: tioj upload-problem [OPTIONS] {tps_dir} [problem_id]

 Upload a problem directory in tps format to TIOJ. Need admin permission.

 Every part is uploaded by default. Passing --update-* uploads only the mentioned parts,
 while passing --no-update-* uploads everything but the mentioned parts. Mixing the two
 styles is an error.

╭─ Arguments ──────────────────────────────────────────────────────────────────────────────────────╮
│ *    tps_dir         <dir>  Path to the tps directory. [required]                                │
│      problem_id      <str>  The corresponding TIOJ problem id. Leave blank if you want to use    │
│                             'tioj_problem_id' in problem.json; Use 'new' to upload the problem   │
│                             to a new empty problem.                                              │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
╭─ Options ────────────────────────────────────────────────────────────────────────────────────────╮
│ --update-metadata             --no-update-metadata         <bool>  Update the metadata in        │
│                                                                    problem.json and the          │
│                                                                    statements.                   │
│ --update-sample               --no-update-sample           <bool>  Update the sample testcases.  │
│ --update-checker              --no-update-checker          <bool>  Update the checker.           │
│ --update-grader               --no-update-grader           <bool>  Update the header and grader. │
│ --update-testdata             --no-update-testdata         <bool>  Update the testcases.         │
│                                                                    --no-update-testdata will     │
│                                                                    give an effective speed up    │
│                                                                    when you don't want to update │
│                                                                    testcases.                    │
│ --update-subtasks-data        --no-update-subtasks-data    <bool>  Update the subtasks' data.    │
│ --clear-missing-statements                                 <bool>  Clear a statement field on    │
│                                                                    TIOJ when the tps directory   │
│                                                                    has no file for it, instead   │
│                                                                    of leaving whatever TIOJ      │
│                                                                    already holds there.          │
│ --help                                                     <bool>  Show this message and exit.   │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## `tioj verify-problem`

```text
Usage: tioj verify-problem [OPTIONS] {tps_dir}

 Verify that a problem directory has a valid tps format, which is ready to be uploaded to TIOJ.

╭─ Arguments ──────────────────────────────────────────────────────────────────────────────────────╮
│ *    tps_dir      <dir>  Path to the tps directory. [required]                                   │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
╭─ Options ────────────────────────────────────────────────────────────────────────────────────────╮
│ --help        <bool>  Show this message and exit.                                                │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## `tioj update-testcase`

```text
Usage: tioj update-testcase [OPTIONS] {tps_dir} [problem_id]

 Update the testcase of a problem only. Need admin permission.

╭─ Arguments ──────────────────────────────────────────────────────────────────────────────────────╮
│ *    tps_dir         <dir>  Path to the tps directory. [required]                                │
│      problem_id      <str>  The corresponding TIOJ problem id. Leave blank if you want to use    │
│                             'tioj_problem_id' in problem.json.                                   │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
╭─ Options ────────────────────────────────────────────────────────────────────────────────────────╮
│ --update-file    --no-update-file    <bool>  Whether you want to update the input and output     │
│                                              file. You can turn on --no-update-file to speed up  │
│                                              if you only need to update the metadata (e.g., time │
│                                              limit) of the testcases.                            │
│                                              [default: update-file]                              │
│ --help                               <bool>  Show this message and exit.                         │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## `tioj update-metadata`

```text
Usage: tioj update-metadata [OPTIONS] {problem_id} {attribute} {content}

 Update a metadata attribute of a problem only. Need admin permission.

╭─ Arguments ──────────────────────────────────────────────────────────────────────────────────────╮
│ *    problem_id      <str>  The TIOJ problem id. [required]                                      │
│ *    attribute       <str>  The attribute name, which must be listed in                          │
│                             'tioj_instance.auto_parse' of the file 'tioj_instance_settings.toml' │
│                             to match the corresponding attribute on TIOJ.                        │
│                             [required]                                                           │
│ *    content         <str>  The content of the metadata. It will fail if the input is not valid  │
│                             for TIOJ. You can see 'metadata.schema' to learn valid inputs.       │
│                             [required]                                                           │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
╭─ Options ────────────────────────────────────────────────────────────────────────────────────────╮
│ --help        <bool>  Show this message and exit.                                                │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## `tioj update-tag`

```text
Usage: tioj update-tag [OPTIONS] {problem_id} [tags]...

 Update the tags of a problem. The tags already on TIOJ are kept unless --remove or --clear says
 otherwise. Need admin permission.

╭─ Arguments ──────────────────────────────────────────────────────────────────────────────────────╮
│ *    problem_id      <str>        The TIOJ problem id. [required]                                │
│      tags...         <list[str]>  The tags to work on. A single argument may hold several of     │
│                                   them separated by commas.                                      │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
╭─ Options ────────────────────────────────────────────────────────────────────────────────────────╮
│ --remove    -r      <bool>  Remove the given tags instead of adding them.                        │
│ --clear             <bool>  Drop the existing tags first. On its own it empties the list,        │
│                             together with tags it replaces them.                                 │
│ --solution  -s      <bool>  Work on the solution tags instead of the ones shown to everyone.     │
│ --help              <bool>  Show this message and exit.                                          │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## `tioj submit`

```text
Usage: tioj submit [OPTIONS] {problem_id} [path]

 Submit local program to TIOJ problem "problem_id".

╭─ Arguments ──────────────────────────────────────────────────────────────────────────────────────╮
│ *    problem_id      <str>  The TIOJ problem id. [required]                                      │
│      path            <str>  The path to your program source. Not needed with --list-compilers.   │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
╭─ Options ────────────────────────────────────────────────────────────────────────────────────────╮
│ --compiler              <str>               The compiler, named the way TIOJ names it, for       │
│                                             example "c++17" or "python3". Defaults to the one    │
│                                             configured for the source file's extension. Use      │
│                                             --list-compilers to see what the problem accepts.    │
│ --list-compilers        <bool>              Print the compilers the problem accepts and exit,    │
│                                             instead of submitting anything.                      │
│ --wait                  <bool>              Wait for the submission to be judged and report its  │
│                                             verdict.                                             │
│ --max-time              <bool>              With --wait, also report the largest time the        │
│                                             submission spent on one testcase, which is the one   │
│                                             to compare against the time limit.                   │
│ --wait-timeout          <int range> [x>=0]  How many seconds --wait gives up after. Zero waits   │
│                                             for as long as it takes.                             │
│                                             [default: 300]                                       │
│ --replacement           <str>               Replace keyword(s) to specific string(s). Doesn't    │
│                                             support ':', ',', and whitespace in keywords or      │
│                                             strings. Format:                                     │
│                                             keyword1:string1,keyword2:string2,...                │
│ --help                  <bool>              Show this message and exit.                          │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
```

<!-- END GENERATED_CLI -->
