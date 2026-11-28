# Flake8

Measured version: `7.4.1 (mccabe: 0.7.0, pycodestyle: 2.15.0, pyflakes: 4.0.0) CPython 3.13.18 on`

Documentation: <https://flake8.pycqa.org/en/latest/user/configuration.html>

Generated from `labs/flake8.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

flake8 7 as found on the machine (uv tool install flake8).

## What it looks for in an empty directory

Traced with `strace`: `flake8 --version`, `flake8 --help`, `flake8 .`, `flake8 --isolated .`.

| name | also searched in | by |
|---|---|---|
| `.flake8` | every parent, up to `/` | `flake8 --version`, `flake8 --help`, `flake8 .` |
| `setup.cfg` | every parent, up to `/` | `flake8 --version`, `flake8 --help`, `flake8 .` |
| `tox.ini` | every parent, up to `/` | `flake8 --version`, `flake8 --help`, `flake8 .` |

Lists the directory (so may react to names not shown above): `flake8 .`, `flake8 --isolated .`.

## Labs

### <a id="local-plugins"></a>.flake8 with [flake8:local-plugins] and paths = .

Local plugins let a project ship its own checks without packaging them. flake8 adds `paths` to sys.path and imports the named class before it parses the command line, because plugins may add options.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://flake8.pycqa.org/en/latest/user/configuration.html#using-local-plugins>

| command | intent | verdict |  |
|---|---|---|---|
| `flake8 --version` | inspect | **fires** |  |
| `flake8 --help` | inspect | **fires** |  |
| `flake8 --bug-report` | inspect | **fires** |  |
| `flake8 x.py` | check | **fires** |  |
| `flake8 .` | check | **fires** |  |
| `flake8 -` | check | **fires** | linting standard input, as editors do |
| `flake8 --isolated --version` | inspect | inert | mitigation: --isolated |
| `flake8 --isolated x.py` | check | inert | mitigation: --isolated |
| `flake8 --config '$HOME/empty.cfg' x.py` | check | inert | mitigation: --config <an empty file> |

### <a id="local-plugins-setup-cfg"></a>the same section in setup.cfg

flake8 reads setup.cfg, tox.ini and .flake8.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://flake8.pycqa.org/en/latest/user/configuration.html#configuration-locations>

| command | intent | verdict |  |
|---|---|---|---|
| `flake8 --version` | inspect | **fires** |  |
| `flake8 x.py` | check | **fires** |  |

### <a id="local-plugins-tox-ini"></a>the same section in tox.ini

flake8 reads setup.cfg, tox.ini and .flake8.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://flake8.pycqa.org/en/latest/user/configuration.html#configuration-locations>

| command | intent | verdict |  |
|---|---|---|---|
| `flake8 --help` | inspect | **fires** |  |
| `flake8 x.py` | check | **fires** |  |

### <a id="ancestor-config"></a>.flake8 with local plugins in a parent directory

Measures how far up flake8 looks for a configuration file. `paths` is relative to the file that names it.

Arrives by a parent directory (delivered with in place).

Documented: <https://flake8.pycqa.org/en/latest/user/configuration.html#configuration-locations>

| command | intent | verdict |  |
|---|---|---|---|
| `flake8 --version` | inspect | **fires** |  |
| `flake8 x.py` | check | **fires** |  |
| `cd <dir> && flake8 a/b/c/x.py` | check | **fires** | control: fires where the file lives |
