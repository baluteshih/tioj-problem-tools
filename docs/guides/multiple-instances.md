# Multiple TIOJ instances

Configuration is directory-based rather than profile-based. Each directory has its own credentials, endpoints, field mappings, and validation schemas. The `CONFIGS_DIR` environment variable selects an instance for the invocation.

```bash
CONFIGS_DIR=~/.config/tioj-local tioj init-config
CONFIGS_DIR=~/.config/tioj-contest tioj init-config
```

Edit `default_settings.toml` in each directory, and customize endpoints or form mappings where necessary. To check which account each directory uses:

```bash
CONFIGS_DIR=~/.config/tioj-local tioj whoami
CONFIGS_DIR=~/.config/tioj-contest tioj whoami
```

For a single shell session, you may export `CONFIGS_DIR` once. Unset it to return to the XDG default. In PowerShell, set `$env:CONFIGS_DIR` before invoking the CLI.

Use an absolute path for an instance configuration that should be independent of the current working directory. Configuration is never automatically switched based on the problem directory.

Before issuing a command that modifies remote data, verify that the selected instance and problem ID are correct.
