# Black

Measured version: `black, 26.5.1 (compiled: yes)`

Documentation: <https://black.readthedocs.io/en/stable/usage_and_configuration/the_basics.html>

Generated from `labs/black.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

black 26 as found on the machine (uv tool install black). No labs: the documentation describes no configuration key that runs code.

## What it looks for in an empty directory

Traced with `strace`: `black --version`, `black --check .`, `black --diff .`, `echo 'x = 1' \| black --check -`, `black --check --verbose .`.

| name | also searched in | by |
|---|---|---|
| `-` | this directory only | `echo 'x = 1' \| black --check -` |
| `.git` | every parent, up to `/` | `black --check .`, `black --diff .`, `echo 'x = 1' \| black --check -`, `black --check --verbose .` |
| `.gitignore` | `/` as well (not the directories between) | `black --check .`, `black --diff .`, `black --check --verbose .` |
| `.hg` | every parent, up to `/` | `black --check .`, `black --diff .`, `echo 'x = 1' \| black --check -`, `black --check --verbose .` |
| `pyproject.toml` | every parent, up to `/` | `black --check .`, `black --diff .`, `echo 'x = 1' \| black --check -`, `black --check --verbose .` |

Lists the directory (so may react to names not shown above): `black --check .`, `black --diff .`, `black --check --verbose .`.

## Labs
