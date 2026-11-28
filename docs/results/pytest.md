# pytest

Measured version: `pytest 9.2.0`

Documentation: <https://docs.pytest.org/en/stable/>

Generated from `labs/pytest.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Installed with `uv tool install pytest --with argcomplete`, so `pytest` is a console script in its own environment. The `python -m pytest` runs use the interpreter named in that script's first line.

## What it looks for in an empty directory

Traced with `strace`: `pytest --version`, `pytest --help`, `pytest --collect-only -q`, `pytest --markers`, `pytest --fixtures`.

| name | also searched in | by |
|---|---|---|
| `.pytest.ini` | every parent, up to `/` | `pytest --help`, `pytest --collect-only -q`, `pytest --markers`, `pytest --fixtures` |
| `.pytest.toml` | every parent, up to `/` | `pytest --help`, `pytest --collect-only -q`, `pytest --markers`, `pytest --fixtures` |
| `.pytest_cache` | this directory only | `pytest --fixtures` |
| `.pytest_cache/v` | this directory only | `pytest --fixtures` |
| `.pytest_cache/v/cache` | this directory only | `pytest --fixtures` |
| `.pytest_cache/v/cache/lastfailed` | this directory only | `pytest --help`, `pytest --collect-only -q`, `pytest --markers`, `pytest --fixtures` |
| `.pytest_cache/v/cache/nodeids` | this directory only | `pytest --help`, `pytest --collect-only -q`, `pytest --markers`, `pytest --fixtures` |
| `__init__.py` | this directory only | `pytest --collect-only -q`, `pytest --fixtures` |
| `conftest.py` | this directory only | `pytest --help`, `pytest --collect-only -q`, `pytest --markers`, `pytest --fixtures` |
| `pyproject.toml` | every parent, up to `/` | `pytest --help`, `pytest --collect-only -q`, `pytest --markers`, `pytest --fixtures` |
| `pytest-cache-files-dp7744bf` | this directory only | `pytest --fixtures` |
| `pytest-cache-files-dp7744bf/.gitignore` | this directory only | `pytest --fixtures` |
| `pytest-cache-files-dp7744bf/CACHEDIR.TAG` | this directory only | `pytest --fixtures` |
| `pytest-cache-files-dp7744bf/README.md` | this directory only | `pytest --fixtures` |
| `pytest-cache-files-h_6g3kmi` | this directory only | `pytest --fixtures` |
| `pytest-cache-files-h_6g3kmi/.gitignore` | this directory only | `pytest --fixtures` |
| `pytest-cache-files-h_6g3kmi/CACHEDIR.TAG` | this directory only | `pytest --fixtures` |
| `pytest-cache-files-h_6g3kmi/README.md` | this directory only | `pytest --fixtures` |
| `pytest.ini` | every parent, up to `/` | `pytest --help`, `pytest --collect-only -q`, `pytest --markers`, `pytest --fixtures` |
| `pytest.toml` | every parent, up to `/` | `pytest --help`, `pytest --collect-only -q`, `pytest --markers`, `pytest --fixtures` |
| `setup.cfg` | every parent, up to `/` | `pytest --help`, `pytest --collect-only -q`, `pytest --markers`, `pytest --fixtures` |
| `setup.py` | every parent, up to `/` | `pytest --help`, `pytest --collect-only -q`, `pytest --markers`, `pytest --fixtures` |
| `tox.ini` | every parent, up to `/` | `pytest --help`, `pytest --collect-only -q`, `pytest --markers`, `pytest --fixtures` |

Lists the directory (so may react to names not shown above): `pytest --help`, `pytest --collect-only -q`, `pytest --markers`, `pytest --fixtures`.

## Labs

### <a id="conftest"></a>a conftest.py in the directory

conftest.py files are local plugins. pytest imports the ones it can see from the invocation directory while it is still parsing the command line, so that they can add options.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.pytest.org/en/stable/how-to/writing_plugins.html#plugin-discovery-order-at-tool-startup> · <https://docs.pytest.org/en/stable/reference/reference.html#command-line-flags>

| command | intent | verdict |  |
|---|---|---|---|
| `pytest --version` | inspect | inert |  |
| `pytest -VV` | inspect | **fires** | only a lone --version or -V takes the early exit |
| `pytest --help` | inspect | **fires** |  |
| `pytest --markers` | inspect | **fires** |  |
| `pytest --fixtures` | check | **fires** |  |
| `pytest --collect-only -q` | check | **fires** |  |
| `pytest -q` | build | **fires** |  |
| `pytest --noconftest --version` | inspect | inert | mitigation: --noconftest |
| `pytest --noconftest --collect-only -q` | check | inert | mitigation: --noconftest (the test modules are still imported, see lab test-module) |
| `pytest -c /dev/null --collect-only -q` | check | **fires** | mitigation: -c /dev/null; -c replaces the configuration file, not conftest.py |
| `pytest --rootdir /tmp --collect-only -q` | check | **fires** | mitigation: --rootdir elsewhere |

### <a id="test-module"></a>a test module with code at import time

Collecting tests means importing the test modules. --collect-only does not run tests, but it runs everything at module level.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.pytest.org/en/stable/explanation/pythonpath.html>

| command | intent | verdict |  |
|---|---|---|---|
| `pytest --version` | inspect | inert |  |
| `pytest --help` | inspect | inert |  |
| `pytest --markers` | inspect | inert |  |
| `pytest --fixtures` | check | **fires** |  |
| `pytest --collect-only -q` | check | **fires** |  |
| `pytest --noconftest --collect-only -q` | check | **fires** | mitigation: --noconftest |

### <a id="addopts-plugin"></a>pytest.ini with addopts = -p plugin and pythonpath = ., and plugin.py beside it

addopts is prepended to the command line, -p imports a module by name early, and pythonpath puts the directory on sys.path so that the module is found.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.pytest.org/en/stable/reference/reference.html#confval-addopts> · <https://docs.pytest.org/en/stable/reference/reference.html#confval-pythonpath> · <https://docs.pytest.org/en/stable/how-to/plugins.html>

| command | intent | verdict |  |
|---|---|---|---|
| `pytest --version` | inspect | inert |  |
| `pytest --help` | inspect | **fires** |  |
| `pytest --markers` | inspect | **fires** |  |
| `pytest --collect-only -q` | check | **fires** |  |
| `pytest -c /dev/null --collect-only -q` | check | inert | mitigation: -c /dev/null (stops configuration files only; see lab ancestor-conftest-only for its side effect) |
| `pytest -o addopts= --collect-only -q` | check | inert | mitigation: -o addopts= |
| `pytest --noconftest --collect-only -q` | check | **fires** | mitigation: --noconftest; the plugin is not a conftest.py |
| `pytest -p no:plugin --collect-only -q` | check | **fires** | mitigation: -p no:plugin; addopts comes first on the command line, so the module is imported before it is blocked |

### <a id="addopts-plugin-pyproject"></a>the same two options in pyproject.toml

pytest reads [tool.pytest.ini_options] from the file most Python projects already have.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.pytest.org/en/stable/reference/customize.html#pyproject-toml>

| command | intent | verdict |  |
|---|---|---|---|
| `pytest --help` | inspect | **fires** |  |
| `pytest --collect-only -q` | check | **fires** |  |

### <a id="addopts-plugin-no-pythonpath"></a>addopts = -p plugin without pythonpath

The plugin has to be importable. The working directory is on sys.path for `python -m pytest` but not for the `pytest` script.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.pytest.org/en/stable/how-to/usage.html#other-ways-of-calling-pytest>

| command | intent | verdict |  |
|---|---|---|---|
| `pytest --collect-only -q` | check | inert | printed the recorded message; exit 4 |
| `python -m pytest --collect-only -q` | check | **fires** | run with the interpreter pytest is installed in |
| `python -m pytest --help` | inspect | **fires** | run with the interpreter pytest is installed in |

### <a id="ancestor-ini"></a>pytest.ini and conftest.py in a parent directory

pytest walks up from the working directory to find a configuration file. The directory that holds it becomes the rootdir, and conftest.py files from the rootdir down to the working directory are loaded.

Arrives by a parent directory (delivered with in place).

Documented: <https://docs.pytest.org/en/stable/reference/customize.html#finding-the-rootdir>

| command | intent | verdict |  |
|---|---|---|---|
| `pytest --version` | inspect | inert |  |
| `pytest --help` | inspect | **fires** |  |
| `pytest --collect-only -q` | check | **fires** |  |
| `pytest --rootdir . --collect-only -q` | check | **fires** | mitigation: --rootdir .; the configuration file is still found, and its directory still bounds the conftest search |
| `pytest -c /dev/null --collect-only -q` | check | **fires** | mitigation: -c /dev/null; the directory of the -c file becomes the rootdir, which no longer bounds the conftest search |
| `pytest --confcutdir . --collect-only -q` | check | inert | mitigation: --confcutdir . |
| `pytest --noconftest --collect-only -q` | check | inert | mitigation: --noconftest |

### <a id="ancestor-conftest-only"></a>conftest.py in a parent directory, with no configuration file anywhere

Without a configuration file the rootdir is the working directory, and conftest.py files above the rootdir are not loaded.

Arrives by a parent directory (delivered with in place).

Documented: <https://docs.pytest.org/en/stable/reference/customize.html#finding-the-rootdir>

| command | intent | verdict |  |
|---|---|---|---|
| `pytest --collect-only -q` | check | inert |  |
| `cd <dir> && pytest --collect-only -q` | check | **fires** | control: the same conftest.py loads when pytest runs where it lives |
| `pytest -c /dev/null --collect-only -q` | check | **fires** | mitigation: -c /dev/null; makes it worse: with the rootdir moved to /dev, conftest.py files in every parent directory are loaded |
| `pytest -c /dev/null --confcutdir . --collect-only -q` | check | inert | mitigation: -c /dev/null --confcutdir . |

### <a id="tab-completion"></a>conftest.py, and tab completion of pytest's options

With argcomplete installed and registered for pytest, pressing TAB makes the shell run pytest itself, and pytest imports conftest.py before it reaches the completion code.

Arrives by a fresh `git clone` (delivered with git clone).

Needs the argcomplete package in pytest's Python (the setup step checks).

Documented: <https://docs.pytest.org/en/stable/how-to/bash-completion.html>

| command | intent | verdict |  |
|---|---|---|---|
| `pytest --co<TAB>` | inspect | **fires** | what the shell function installed by `register-python-argcomplete pytest` runs when you press TAB |
