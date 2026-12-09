# Configuration

Run `tioj init-config` to set up configuration or add missing files after an upgrade. It copies the bundled example TOML files and JSON schemas into the selected configuration directory, and never overwrites existing files.

## Configuration directory

The CLI uses the first applicable location:

1. `CONFIGS_DIR`, if set. Relative paths are resolved from the working directory.
2. `$XDG_CONFIG_HOME/tioj-problem-tools`, if `XDG_CONFIG_HOME` is an absolute path.
3. `~/.config/tioj-problem-tools`.

An example on a POSIX shell:

```bash
tioj init-config
```

The output identifies the chosen directory. Edit its `default_settings.toml`:

```toml
[default]
tioj_url = "https://your-tioj.example"
tioj_username = "your-username"
tioj_password = ""
```

Keep the rest of the generated file. A blank username, password, or URL is entered interactively when required. Leaving the password blank avoids storing it in the configuration file. Keep local credentials out of Git.

Check the account:

```bash
tioj whoami
tioj isadmin
```

## What each file controls

| File | Role |
| --- | --- |
| `default_settings.toml` | Login details, schema locations, model-solution verdict, and header expansion. |
| `path_settings.toml` | Local problem-directory layout. See [path settings](../reference/path-settings.md). |
| `endpoints_settings.toml` | TIOJ URL paths. |
| `tioj_instance_settings.toml` | Form field names, compiler mappings, and page identifiers. See [instance settings](../reference/instance-settings.md). |
| `metadata.schema`, `solutions.schema`, `subtasks.schema` | JSON validation rules for TPS packages. |
| `tmt_metadata.schema`, `tmt_verdicts.schema` | JSON Schema validation rules for TMT YAML files. |

The path placeholders `{CONFIGS_DIR}` and `{RESOURCES_DIR}` refer to the selected configuration directory and bundled resources, respectively. `{SCRIPT_DIR}` remains available for legacy configurations and can be explicitly overridden via the environment.

To upgrade an old checkout, back up its local `configs/` directory. Set `CONFIGS_DIR` to its absolute path, or transfer your custom values into the new configuration. `init-config` fills in missing files, but does not merge new keys into existing files; compare old settings with the new templates when upgrading.

See [multiple instances](../guides/multiple-instances.md) for account and instance switching.
