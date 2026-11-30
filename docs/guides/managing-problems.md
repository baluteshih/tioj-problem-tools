# Managing problems

The following operations require administrator permission.

## Metadata and tags

Update a single mapped metadata attribute:

```bash
tioj update-metadata 1234 title 'New title'
```

Attribute names must exist in `[tioj_instance.auto_parse]`. See the [metadata](../reference/metadata.md) and [instance settings](../reference/instance-settings.md) references.

Add, remove, or replace tags without re-uploading the problem:

```bash
tioj update-tag 1234 dp graph
tioj update-tag 1234 dp --remove
tioj update-tag 1234 --clear math
tioj update-tag 1234 --clear
```

Use `--solution` to work with solution tags instead. The tool preserves existing tags unless you request their removal or replacement. `--remove` and `--clear` cannot be combined.

## Create or reset problems

```bash
tioj create-empty-problem 1
```

New empty problems are invisible by default. The `delete-problem` command resets contents and retains the problem ID, rather than deleting the TIOJ database record.

!!! warning
    Resetting a problem erases its samples, testdata, subtasks, and configured metadata/statement fields. The CLI asks for confirmation by default.

```bash
tioj delete-problem 1234
```

## Delete a submission

```bash
tioj delete-submission 5678
```

The CLI checks that the submission belongs to the logged-in account and asks for confirmation before deletion. See [CLI reference](../reference/cli.md) for the options. Use this only for submissions you are authorized to manage.
