# Submitting solutions

A configured TIOJ account can submit local solution files; administrator permission is not required for the `submit` command.

```bash
tioj submit 1234 solution.cpp
```

The CLI reads the compiler options from the problem's submission form. With no explicit compiler argument, it resolves a compiler using the source extension and the configured extension mapping.

## Select a compiler

```bash
tioj submit 1234 --list-compilers
tioj submit 1234 solution.cpp --compiler c++17
```

Names and aliases are case-insensitive. Compiler IDs are retrieved from TIOJ at runtime. If the requested compiler is not offered for that problem, the command fails rather than selecting an unrelated compiler.

## Wait for the result

```bash
tioj submit 1234 solution.cpp --wait --wait-timeout 120
tioj submit 1234 solution.cpp --wait --max-time
```

`--wait-timeout` defaults to 300 seconds; `0` waits indefinitely. Negative values are rejected. `--max-time` requires `--wait` and reports the largest individual testcase time in milliseconds, when available, rather than the sum of all testcase times.

If waiting times out, the submission itself may already exist on TIOJ and continue judging. Check the submission URL instead of automatically submitting again.

## Source substitution

`--replacement 'OLD:NEW,OTHER:VALUE'` replaces the named strings in the submitted content, without editing the local file. The format does not support commas, colons, or whitespace within replacement items.

See the [CLI reference](../reference/cli.md) for the full command syntax.
