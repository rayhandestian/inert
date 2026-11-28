# pip

Measured version: `pip 26.2.1 from /usr/local/lib/python3.13/site-packages/pip (python 3.13)`

Documentation: <https://pip.pypa.io/en/stable/>

Generated from `labs/pip.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

pip 26 as found on the machine (system Python 3.13, run as root). Nothing is downloaded and nothing is installed outside the run's own directories: every install command is `pip install --user`, and every run has PYTHONUSERBASE and TMPDIR pointing into the empty HOME of the run, PIP_NO_INDEX=1, PIP_DISABLE_PIP_VERSION_CHECK=1 and PIP_FIND_LINKS=/opt/inert-wheels (made beforehand with `pip download --only-binary :all: -d /opt/inert-wheels setuptools wheel hatchling pdm-backend poetry-core`; the setup.py lab needs setuptools from it). Do not remove --user: as root, a plain `pip install .` writes into the system site-packages.

Every run has these variables set: `PIP_DISABLE_PIP_VERSION_CHECK=1`, `PIP_FIND_LINKS=/opt/inert-wheels`, `PIP_NO_INDEX=1`, `PYTHONUSERBASE=$HOME/pyuser`, `TMPDIR=$HOME`.

## What it looks for in an empty directory

Traced with `strace`: `pip --version`, `pip list`, `pip check`, `pip config list`, `pip config debug`.

Nothing. None of these commands looked for any file in the working directory or its parents.

## Labs

### <a id="setup-py"></a>a setup.py in the directory

A project without pyproject.toml is built with setuptools, which executes setup.py. pip does that in an isolated build environment for every command that needs the project's metadata or a wheel.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://pip.pypa.io/en/stable/reference/build-system/> · <https://pip.pypa.io/en/stable/cli/pip_install/>

| command | intent | verdict |  |
|---|---|---|---|
| `pip --version` | inspect | inert |  |
| `pip list` | inspect | inert |  |
| `pip freeze` | inspect | inert |  |
| `pip check` | inspect | inert | exit 1 |
| `pip config list` | inspect | inert |  |
| `pip install --user .` | sync | **fires** |  |
| `pip install --user -e .` | sync | **fires** |  |
| `pip install --user --dry-run .` | sync | **fires** | nothing is installed, but pip has to ask the project for its metadata |
| `pip download --no-deps -d '$HOME/dl' .` | sync | **fires** |  |
| `pip wheel --no-deps -w '$HOME/wheels' .` | build | **fires** |  |
| `pip install --user --only-binary :all: .` | sync | **fires** | mitigation: --only-binary :all:; applies to packages from an index, not to a directory you name |

### <a id="in-tree-backend"></a>pyproject.toml whose build backend is a module in the tree (backend-path)

PEP 517 lets a project name any importable object as its build backend, and backend-path makes pip import it from the source tree itself.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://pip.pypa.io/en/stable/reference/build-system/> · <https://peps.python.org/pep-0517/#in-tree-build-backends>

| command | intent | verdict |  |
|---|---|---|---|
| `pip --version` | inspect | inert |  |
| `pip list` | inspect | inert |  |
| `pip freeze` | inspect | inert |  |
| `pip check` | inspect | inert | exit 1 |
| `pip config list` | inspect | inert |  |
| `pip install --user .` | sync | **fires** |  |
| `pip install --user -e .` | sync | **fires** |  |
| `pip install --user --dry-run .` | sync | **fires** | nothing is installed, but pip has to ask the project for its metadata |
| `pip download --no-deps -d '$HOME/dl' .` | sync | **fires** |  |
| `pip wheel --no-deps -w '$HOME/wheels' .` | build | **fires** |  |
| `pip install --user --only-binary :all: .` | sync | **fires** | mitigation: --only-binary :all: |
| `pip install --user --no-build-isolation .` | sync | **fires** | mitigation: --no-build-isolation; not a mitigation: the backend runs in your own environment instead of a temporary one |

### <a id="requirements-file"></a>requirements files that name the directory itself (`.` and `-e .`)

A requirements file may list local paths. Installing from it builds them like any other source tree.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://pip.pypa.io/en/stable/reference/requirements-file-format/> · <https://pip.pypa.io/en/stable/topics/secure-installs/#hash-checking-mode>

| command | intent | verdict |  |
|---|---|---|---|
| `pip install --user -r requirements.txt` | sync | **fires** |  |
| `pip install --user -r requirements-dev.txt` | sync | **fires** |  |
| `pip install --user --dry-run -r requirements.txt` | sync | **fires** | nothing is installed, but pip has to ask the project for its metadata |
| `pip download --no-deps -d '$HOME/dl' -r requirements.txt` | sync | **fires** |  |
| `pip install --user --only-binary :all: -r requirements.txt` | sync | **fires** | mitigation: --only-binary :all: |
| `pip install --user --require-hashes -r requirements.txt` | sync | inert | mitigation: --require-hashes: hash-checking mode refuses requirements that are directories; printed the recorded message; exit 1 |
| `pip install --user --require-hashes -r requirements-dev.txt` | sync | inert | mitigation: --require-hashes; printed the recorded message; exit 1 |
