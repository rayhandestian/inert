# Ruff

Measured version: `ruff 0.16.9`

Documentation: <https://docs.astral.sh/ruff/configuration/>

Generated from `labs/ruff.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

ruff 0.16 as found on the machine (uv tool install ruff). No labs: the documentation describes no configuration key that runs code.

## What it looks for in an empty directory

Traced with `strace`: `ruff --version`, `ruff check --no-cache .`, `ruff format --check --no-cache .`, `ruff check --show-settings --no-cache .`, `echo 'x = 1' \| ruff check --no-cache -`.

| name | also searched in | by |
|---|---|---|
| `-` | this directory only | `echo 'x = 1' \| ruff check --no-cache -` |
| `.git` | every parent, up to `/` | `ruff check --no-cache .`, `ruff format --check --no-cache .`, `ruff check --show-settings --no-cache .` |
| `.git/info/exclude` | every parent, up to `/` | `ruff check --no-cache .`, `ruff format --check --no-cache .`, `ruff check --show-settings --no-cache .` |
| `.gitignore` | every parent, up to `/` | `ruff check --no-cache .`, `ruff format --check --no-cache .`, `ruff check --show-settings --no-cache .` |
| `.ignore` | every parent, up to `/` | `ruff check --no-cache .`, `ruff format --check --no-cache .`, `ruff check --show-settings --no-cache .` |
| `.jj` | every parent, up to `/` | `ruff check --no-cache .`, `ruff format --check --no-cache .`, `ruff check --show-settings --no-cache .` |
| `.ruff.toml` | every parent, up to `/` | `ruff check --no-cache .`, `ruff format --check --no-cache .`, `ruff check --show-settings --no-cache .`, `echo 'x = 1' \| ruff check --no-cache -` |
| `pyproject.toml` | every parent, up to `/` | `ruff check --no-cache .`, `ruff format --check --no-cache .`, `ruff check --show-settings --no-cache .`, `echo 'x = 1' \| ruff check --no-cache -` |
| `ruff.toml` | every parent, up to `/` | `ruff check --no-cache .`, `ruff format --check --no-cache .`, `ruff check --show-settings --no-cache .`, `echo 'x = 1' \| ruff check --no-cache -` |

Lists the directory (so may react to names not shown above): `ruff check --no-cache .`, `ruff format --check --no-cache .`, `ruff check --show-settings --no-cache .`.

## Labs
