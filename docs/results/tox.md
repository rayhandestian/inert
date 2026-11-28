# tox

Measured version: `4.67.17 from /root/.local/share/uv/tools/tox/lib/python3.13/site-packages/tox/__init__.py`

Documentation: <https://tox.wiki/en/latest/>

Generated from `labs/tox.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Installed with `uv tool install tox` (tox 4). Not measured: `requires =` in [tox] makes any tox command build a provisioning environment and install from the package index, which needs the network.

## What it looks for in an empty directory

Traced with `strace`: `tox --version`, `tox --help`, `tox list`, `tox config`.

| name | also searched in | by |
|---|---|---|
| `.tox` | this directory only | `tox list`, `tox config` |
| `.tox/py` | this directory only | `tox config` |
| `.tox/py/pyvenv.cfg` | this directory only | `tox config` |
| `pyproject.toml` | every parent, up to `/` | `tox --version`, `tox --help`, `tox list`, `tox config` |
| `setup.cfg` | every parent, up to `/` | `tox --version`, `tox --help`, `tox list`, `tox config` |
| `setup.py` | this directory only | `tox list`, `tox config` |
| `tox.ini` | every parent, up to `/` | `tox --version`, `tox --help`, `tox list`, `tox config` |
| `tox.toml` | every parent, up to `/` | `tox --version`, `tox --help`, `tox list`, `tox config` |
| `toxfile.py` | this directory only | `tox --version`, `tox --help`, `tox list`, `tox config` |
| `☣.py` | this directory only | `tox --version`, `tox --help`, `tox list`, `tox config` |

## Labs

### <a id="tox-ini"></a>a tox.ini whose test environment runs a command

Commands in tox.ini run when an environment runs. Listing environments and printing the configuration only read the file.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://tox.wiki/en/latest/reference/config.html>

| command | intent | verdict |  |
|---|---|---|---|
| `tox --version` | inspect | inert |  |
| `tox list` | inspect | inert |  |
| `tox -l` | inspect | inert |  |
| `tox config` | inspect | inert |  |
| `tox run` | build | **fires** |  |

### <a id="toxfile"></a>a toxfile.py next to tox.ini

toxfile.py is an inline plugin: a Python module tox imports from the project root so that the project can extend tox without packaging a plugin.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://tox.wiki/en/latest/plugin/getting_started.html>

| command | intent | verdict |  |
|---|---|---|---|
| `tox --version` | inspect | **fires** |  |
| `tox --help` | inspect | **fires** |  |
| `tox list` | inspect | **fires** |  |
| `tox -l` | inspect | **fires** |  |
| `tox config` | inspect | **fires** |  |
| `: > $HOME/tox.ini && tox -c $HOME/tox.ini --version` | inspect | inert | mitigation: -c <an empty tox.ini elsewhere>: toxfile.py is looked for next to the configuration file tox was given. tox also stops seeing the project; no switch was found that keeps tox.ini and skips toxfile.py. |

### <a id="toxfile-alone"></a>a toxfile.py with no tox configuration file

Without a configuration file tox assumes an empty tox.ini in the working directory, and the inline plugin next to it is still imported.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://tox.wiki/en/latest/plugin/getting_started.html>

| command | intent | verdict |  |
|---|---|---|---|
| `tox --version` | inspect | **fires** |  |
| `tox list` | inspect | **fires** |  |

### <a id="ancestor-toxfile"></a>tox.ini and toxfile.py in a parent directory

tox walks up from the working directory to find its configuration file, and imports the toxfile.py beside it.

Arrives by a parent directory (delivered with in place).

Documented: <https://tox.wiki/en/latest/reference/config.html#discovery-and-file-types> · <https://tox.wiki/en/latest/plugin/getting_started.html>

| command | intent | verdict |  |
|---|---|---|---|
| `tox --version` | inspect | **fires** |  |
| `tox list` | inspect | **fires** |  |

### <a id="ancestor-toxfile-alone"></a>a toxfile.py in a parent directory, with no configuration file anywhere

The inline plugin is looked for next to the configuration file only, and the assumed empty one is in the working directory.

Arrives by a parent directory (delivered with in place).

Documented: <https://tox.wiki/en/latest/plugin/getting_started.html>

| command | intent | verdict |  |
|---|---|---|---|
| `tox list` | inspect | inert |  |
| `cd <dir> && tox list` | inspect | **fires** | control: fires where the file lives |
