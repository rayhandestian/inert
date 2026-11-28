# Pylint

Measured version: `pylint 4.1.4`

Documentation: <https://pylint.readthedocs.io/en/stable/user_guide/configuration/all-options.html>

Generated from `labs/pylint.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Installed with `uv tool install pylint` (own virtualenv; the working directory is not on its sys.path).

## What it looks for in an empty directory

Traced with `strace`: `pylint --version`, `pylint --help`, `pylint --list-msgs-enabled`, `pylint x.py`.

| name | also searched in | by |
|---|---|---|
| `.git` | 5 levels up | `pylint --help`, `pylint --list-msgs-enabled`, `pylint x.py` |
| `.hg` | 5 levels up | `pylint --help`, `pylint --list-msgs-enabled`, `pylint x.py` |
| `.pylintrc` | the home directory as well (not the directories between) | `pylint --help`, `pylint --list-msgs-enabled`, `pylint x.py` |
| `.pylintrc.toml` | this directory only | `pylint --help`, `pylint --list-msgs-enabled`, `pylint x.py` |
| `__init__.py` | this directory only | `pylint --help`, `pylint --list-msgs-enabled`, `pylint x.py` |
| `pylintrc` | this directory only | `pylint --help`, `pylint --list-msgs-enabled`, `pylint x.py` |
| `pylintrc.toml` | this directory only | `pylint --help`, `pylint --list-msgs-enabled`, `pylint x.py` |
| `pyproject.toml` | every parent, up to `/` | `pylint --help`, `pylint --list-msgs-enabled`, `pylint x.py` |
| `setup.cfg` | this directory only | `pylint --help`, `pylint --list-msgs-enabled`, `pylint x.py` |
| `tox.ini` | this directory only | `pylint --help`, `pylint --list-msgs-enabled`, `pylint x.py` |
| `x.abi3.so` | this directory only | `pylint x.py` |
| `x.cpython-313-x86_64-linux-gnu.so` | this directory only | `pylint x.py` |
| `x.py` | this directory only | `pylint x.py` |
| `x.pyc` | this directory only | `pylint x.py` |
| `x.so` | this directory only | `pylint x.py` |
| `x/__init__.py` | this directory only | `pylint x.py` |
| `x/__init__.pyc` | this directory only | `pylint x.py` |
| `x/__init__.pyi` | this directory only | `pylint x.py` |

Lists the directory (so may react to names not shown above): `pylint x.py`.

## Labs

### <a id="init-hook"></a>.pylintrc with an init-hook

init-hook is Python code that pylint executes before linting, meant for adjusting sys.path.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://pylint.readthedocs.io/en/stable/user_guide/configuration/all-options.html#init-hook> · <https://pylint.readthedocs.io/en/stable/user_guide/usage/run.html#command-line-options>

| command | intent | verdict |  |
|---|---|---|---|
| `pylint --version` | inspect | inert |  |
| `pylint --help` | inspect | **fires** |  |
| `pylint --list-msgs-enabled` | inspect | **fires** |  |
| `pylint x.py` | check | **fires** |  |
| `pylint --disable=all x.py` | check | **fires** | mitigation: --disable=all; switching every check off does not stop the hook |
| `pylint-config --help` | inspect | **fires** |  |
| `pyreverse --help` | inspect | inert |  |
| `pylint --rcfile '$HOME/empty.pylintrc' --help` | inspect | inert | mitigation: --rcfile <an empty file> |
| `pylint --rcfile '$HOME/empty.pylintrc' x.py` | check | inert | mitigation: --rcfile <an empty file> |
| `pylint --init-hook pass x.py` | check | **fires** | mitigation: --init-hook pass on the command line |

### <a id="init-hook-pyproject"></a>pyproject.toml with [tool.pylint.main] init-hook

The same option in pyproject.toml.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://pylint.readthedocs.io/en/stable/user_guide/usage/run.html#command-line-options>

| command | intent | verdict |  |
|---|---|---|---|
| `pylint --help` | inspect | **fires** |  |
| `pylint x.py` | check | **fires** |  |

### <a id="load-plugins"></a>.pylintrc with load-plugins naming a module in the tree

Plugins are imported by module name, so the directory has to be on sys.path. The documented way to get it there is an init-hook; a pylint that runs from the project's own environment or with PYTHONPATH=. has it already.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://pylint.readthedocs.io/en/stable/user_guide/configuration/all-options.html#load-plugins> · <https://pylint.readthedocs.io/en/stable/development_guide/how_tos/plugins.html>

| command | intent | verdict |  |
|---|---|---|---|
| `pylint x.py` | check | inert | printed the recorded message |
| `PYTHONPATH=. pylint x.py` | check | **fires** | control: with the directory on sys.path the plugin is imported |
| `PYTHONPATH=. pylint --help` | inspect | **fires** | control: the same with PYTHONPATH=. set by the person running it |

### <a id="ancestor-rc"></a>.pylintrc with an init-hook in a parent directory

Pylint looks for its configuration in the working directory, and above it only while the working directory is a Python package (has an __init__.py).

Arrives by a parent directory (delivered with in place).

Documented: <https://pylint.readthedocs.io/en/stable/user_guide/usage/run.html#command-line-options>

| command | intent | verdict |  |
|---|---|---|---|
| `pylint x.py` | check | inert |  |
| `cd <dir> && pylint a/b/c/x.py` | check | **fires** | control: fires where the file lives |

### <a id="ancestor-rc-package"></a>.pylintrc in a parent directory, and __init__.py files all the way down

When the working directory is a package, pylint walks up through the enclosing packages looking for a configuration file.

Arrives by a parent directory (delivered with in place).

Documented: <https://pylint.readthedocs.io/en/stable/user_guide/usage/run.html#command-line-options>

| command | intent | verdict |  |
|---|---|---|---|
| `pylint x.py` | check | **fires** |  |
| `pylint --help` | inspect | **fires** |  |

### <a id="ancestor-pyproject"></a>pyproject.toml with a pylint init-hook in a parent directory

For pyproject.toml alone, pylint searches the parent directories as well, package or not.

Arrives by a parent directory (delivered with in place).

Documented: <https://pylint.readthedocs.io/en/stable/user_guide/usage/run.html#command-line-options>

| command | intent | verdict |  |
|---|---|---|---|
| `pylint x.py` | check | **fires** |  |
| `pylint --help` | inspect | **fires** |  |
| `pylint --rcfile '$HOME/empty.pylintrc' x.py` | check | inert | mitigation: --rcfile <an empty file> |
