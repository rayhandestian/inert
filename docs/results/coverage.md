# coverage.py

Measured version: `Coverage.py, version 7.17.5 with C extension`

Documentation: <https://coverage.readthedocs.io/en/latest/config.html>

Generated from `labs/coverage.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Installed with `uv tool install coverage` (own virtualenv).

## What it looks for in an empty directory

Traced with `strace`: `coverage --version`, `coverage help`, `coverage report`, `coverage debug sys`, `coverage debug config`.

| name | also searched in | by |
|---|---|---|
| `.coverage` | this directory only | `coverage report` |
| `.coveragerc` | this directory only | `coverage report`, `coverage debug sys`, `coverage debug config` |
| `.coveragerc.toml` | this directory only | `coverage report`, `coverage debug sys`, `coverage debug config` |
| `pyproject.toml` | this directory only | `coverage report`, `coverage debug sys`, `coverage debug config` |
| `setup.cfg` | this directory only | `coverage report`, `coverage debug sys`, `coverage debug config` |
| `tox.ini` | this directory only | `coverage report`, `coverage debug sys`, `coverage debug config` |

Lists the directory (so may react to names not shown above): `coverage report`.

## Labs

### <a id="plugins"></a>.coveragerc with [run] plugins naming a module in the tree

Plugins are imported by module name when coverage initialises, which reporting commands also do.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://coverage.readthedocs.io/en/latest/config.html#run-plugins> · <https://coverage.readthedocs.io/en/latest/plugins.html>

| command | intent | verdict |  |
|---|---|---|---|
| `coverage --version` | inspect | inert |  |
| `coverage help` | inspect | inert |  |
| `coverage report` | inspect | **fires** |  |
| `coverage debug sys` | inspect | **fires** |  |
| `coverage debug config` | inspect | inert |  |
| `coverage debug data` | inspect | inert |  |
| `coverage json -o '$HOME/coverage.json'` | edit | **fires** |  |
| `coverage erase` | edit | **fires** |  |
| `coverage run x.py` | build | inert | `run` does not put the working directory on sys.path before plugins load, so this fails instead; printed the recorded message; exit 1 |
| `coverage report '--rcfile=$HOME/empty.coveragerc'` | inspect | inert | mitigation: --rcfile=$HOME/empty.coveragerc; exit 1 |
| `COVERAGE_RCFILE='$HOME/empty.coveragerc' coverage report` | inspect | inert | mitigation: COVERAGE_RCFILE=<an empty file>; exit 1 |

### <a id="plugins-pyproject"></a>pyproject.toml with [tool.coverage.run] plugins

coverage also reads setup.cfg, tox.ini and pyproject.toml.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://coverage.readthedocs.io/en/latest/config.html#configuration-reference>

| command | intent | verdict |  |
|---|---|---|---|
| `coverage report` | inspect | **fires** |  |
| `coverage debug sys` | inspect | **fires** |  |

### <a id="plugins-setup-cfg"></a>setup.cfg with [coverage:run] plugins

coverage also reads setup.cfg, tox.ini and pyproject.toml.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://coverage.readthedocs.io/en/latest/config.html#configuration-reference>

| command | intent | verdict |  |
|---|---|---|---|
| `coverage report` | inspect | **fires** |  |

### <a id="ancestor-rc"></a>.coveragerc with plugins in a parent directory

coverage reads its configuration from the working directory only.

Arrives by a parent directory (delivered with in place).

Documented: <https://coverage.readthedocs.io/en/latest/config.html#configuration-reference>

| command | intent | verdict |  |
|---|---|---|---|
| `coverage report` | inspect | inert | exit 1 |
| `cd <dir> && coverage report` | inspect | **fires** | control: fires where the file lives |
