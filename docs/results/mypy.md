# mypy

Measured version: `mypy 2.4.1 (compiled: yes)`

Documentation: <https://mypy.readthedocs.io/en/stable/config_file.html>

Generated from `labs/mypy.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Installed with `uv tool install mypy`.

## What it looks for in an empty directory

Traced with `strace`: `mypy --version`, `mypy --help`, `mypy .`, `mypy '--cache-dir=$HOME/mypy-cache' -c 'x = 1'`.

| name | also searched in | by |
|---|---|---|
| `.git` | every parent, up to `/` | `mypy .`, `mypy '--cache-dir=$HOME/mypy-cache' -c 'x = 1'` |
| `.hg` | every parent, up to `/` | `mypy .`, `mypy '--cache-dir=$HOME/mypy-cache' -c 'x = 1'` |
| `.mypy.ini` | every parent, up to `/` | `mypy .`, `mypy '--cache-dir=$HOME/mypy-cache' -c 'x = 1'` |
| `<string>` | this directory only | `mypy '--cache-dir=$HOME/mypy-cache' -c 'x = 1'` |
| `mypy.ini` | every parent, up to `/` | `mypy .`, `mypy '--cache-dir=$HOME/mypy-cache' -c 'x = 1'` |
| `pyproject.toml` | every parent, up to `/` | `mypy .`, `mypy '--cache-dir=$HOME/mypy-cache' -c 'x = 1'` |
| `setup.cfg` | every parent, up to `/` | `mypy .`, `mypy '--cache-dir=$HOME/mypy-cache' -c 'x = 1'` |

Lists the directory (so may react to names not shown above): `mypy .`, `mypy '--cache-dir=$HOME/mypy-cache' -c 'x = 1'`.

## Labs

### <a id="plugins-ini"></a>mypy.ini with plugins = ./p.py

A plugin is a Python module that mypy imports into its own process. The configuration file may name it by path.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://mypy.readthedocs.io/en/stable/extending_mypy.html#configuring-mypy-to-use-plugins> · <https://mypy.readthedocs.io/en/stable/config_file.html#confval-plugins>

| command | intent | verdict |  |
|---|---|---|---|
| `mypy --version` | inspect | inert |  |
| `mypy --help` | inspect | inert |  |
| `mypy x.py` | check | **fires** |  |
| `mypy .` | check | **fires** |  |
| `mypy -c 'x = 1'` | check | **fires** | no file of the project is named, the configuration is read all the same |
| `mypy --config-file /dev/null x.py` | check | inert | mitigation: --config-file /dev/null |
| `mypy --config-file= x.py` | check | inert | mitigation: --config-file= (empty) |

### <a id="plugins-setup-cfg"></a>setup.cfg with a [mypy] section and plugins = ./p.py

mypy also reads its section from setup.cfg.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://mypy.readthedocs.io/en/stable/config_file.html#the-mypy-configuration-file>

| command | intent | verdict |  |
|---|---|---|---|
| `mypy x.py` | check | **fires** |  |

### <a id="plugins-pyproject"></a>pyproject.toml with [tool.mypy] plugins

mypy also reads [tool.mypy] from pyproject.toml.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://mypy.readthedocs.io/en/stable/config_file.html#using-a-pyproject-toml-file>

| command | intent | verdict |  |
|---|---|---|---|
| `mypy --version` | inspect | inert |  |
| `mypy x.py` | check | **fires** |  |

### <a id="python-executable"></a>mypy.ini with python_executable pointing at a script in the tree

To find installed packages that ship types, mypy runs the configured interpreter and asks it for its search path.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://mypy.readthedocs.io/en/stable/config_file.html#confval-python_executable> · <https://mypy.readthedocs.io/en/stable/command_line.html#cmdoption-mypy-python-executable>

| command | intent | verdict |  |
|---|---|---|---|
| `mypy --version` | inspect | inert |  |
| `mypy x.py` | check | **fires** |  |
| `mypy --python-executable /usr/local/bin/python3 x.py` | check | inert | mitigation: --python-executable on the command line outranks the file |
| `mypy --no-site-packages x.py` | check | inert | mitigation: --no-site-packages |
| `mypy --config-file /dev/null x.py` | check | inert | mitigation: --config-file /dev/null |

### <a id="ancestor-ini"></a>mypy.ini with plugins in a parent directory

mypy walks up from the working directory until it finds a configuration file or a .git or .hg directory. A plugin path is relative to the configuration file.

Arrives by a parent directory (delivered with in place).

Documented: <https://mypy.readthedocs.io/en/stable/config_file.html#the-mypy-configuration-file>

| command | intent | verdict |  |
|---|---|---|---|
| `mypy x.py` | check | **fires** |  |
| `cd <dir> && mypy a/b/c/x.py` | check | **fires** | control: fires where the file lives |
