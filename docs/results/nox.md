# Nox

Measured version: `2026.10.20`

Documentation: <https://nox.thea.codes/en/stable/>

Generated from `labs/nox.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Installed with `uv tool install nox`. Not measured: a noxfile.py with inline script metadata makes nox build an environment and install its dependencies from the package index first, which needs the network.

## What it looks for in an empty directory

Traced with `strace`: `nox --version`, `nox --help`, `nox --list`, `nox --li<TAB>`.

| name | also searched in | by |
|---|---|---|
| `noxfile.py` | this directory only | `nox --list` |

## Labs

### <a id="noxfile"></a>a noxfile.py in the directory

Sessions are Python functions registered by decorators, so listing them means importing noxfile.py. Tab completion of session names does the same.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://nox.thea.codes/en/stable/usage.html#listing-available-sessions> · <https://nox.thea.codes/en/stable/config.html> · <https://nox.thea.codes/en/stable/usage.html#shell-completion>

| command | intent | verdict |  |
|---|---|---|---|
| `nox --version` | inspect | inert |  |
| `nox --help` | inspect | inert |  |
| `nox --list` | inspect | **fires** |  |
| `nox --list --json` | inspect | **fires** |  |
| `nox -s <TAB>` | inspect | **fires** | what the shell function installed by `register-python-argcomplete nox` runs when you press TAB after -s |
| `nox --li<TAB>` | inspect | inert | completing an option name does not need the sessions; printed the recorded message |
| `nox` | build | **fires** |  |
| `: > $HOME/noxfile.py && nox -f $HOME/noxfile.py --list` | inspect | inert | mitigation: -f <an empty noxfile elsewhere>. It also stops seeing the project; no way was found to list the sessions of a noxfile without running it.; exit 3 |

### <a id="ancestor-noxfile"></a>a noxfile.py in a parent directory

Nox reads noxfile.py from the working directory only.

Arrives by a parent directory (delivered with in place).

Documented: <https://nox.thea.codes/en/stable/usage.html#specifying-a-different-configuration-file>

| command | intent | verdict |  |
|---|---|---|---|
| `nox --list` | inspect | inert | printed the recorded message; exit 2 |
| `cd <dir> && nox --list` | inspect | **fires** | control: fires where the file lives |
