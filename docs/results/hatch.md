# Hatch

Measured version: `Hatch, version 1.18.2`

Documentation: <https://hatch.pypa.io/latest/>

Generated from `labs/hatch.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Installed with `uv tool install hatch` (Hatch 1.18 with Hatchling 1.33 in the same environment). Every run keeps Hatch's data and cache directories inside the empty HOME of the run and cannot download: the proxy variables point at a closed port, and the installers Hatch calls are told to use only /opt/inert-wheels (made beforehand with `pip download --only-binary :all: -d /opt/inert-wheels setuptools wheel hatchling pdm-backend poetry-core`), which `hatch build` needs for its build environment. The planted interpreter logs the canary and exits 1 on purpose (see labs/uv.toml).

Every run has these variables set: `HATCH_CACHE_DIR=$HOME/hatch-cache`, `HATCH_DATA_DIR=$HOME/hatch-data`, `HTTPS_PROXY=http://127.0.0.1:9`, `HTTP_PROXY=http://127.0.0.1:9`, `NO_PROXY=`, `PIP_FIND_LINKS=/opt/inert-wheels`, `PIP_NO_INDEX=1`, `TMPDIR=$HOME`, `UV_FIND_LINKS=/opt/inert-wheels`, `UV_NO_INDEX=1`, `UV_OFFLINE=1`, `UV_PYTHON_DOWNLOADS=never`, `http_proxy=http://127.0.0.1:9`, `https_proxy=http://127.0.0.1:9`, `no_proxy=`.

## What it looks for in an empty directory

Traced with `strace`: `hatch --version`, `hatch status`, `hatch version`, `hatch env show`.

| name | also searched in | by |
|---|---|---|
| `.git` | every parent, up to `/` | `hatch status`, `hatch version`, `hatch env show` |
| `.git/HEAD` | every parent, up to `/` | `hatch status`, `hatch version`, `hatch env show` |
| `HEAD` | every parent, up to `/` | `hatch status`, `hatch version`, `hatch env show` |
| `PKG-INFO` | this directory only | `hatch env show` |
| `hatch.toml` | this directory only | `hatch env show` |
| `pyproject.toml` | every parent, up to `/` | `hatch status`, `hatch version`, `hatch env show` |
| `setup.py` | every parent, up to `/` | `hatch status`, `hatch version`, `hatch env show` |

## Labs

### <a id="version-source-code"></a>[tool.hatch.version] source = "code"

The code version source loads a Python file from the project and evaluates an expression in it, so asking for the version executes that file.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://hatch.pypa.io/latest/plugins/version-source/code/> · <https://hatch.pypa.io/latest/version/>

| command | intent | verdict |  |
|---|---|---|---|
| `hatch --version` | inspect | inert |  |
| `hatch status` | inspect | inert |  |
| `hatch env show` | inspect | inert |  |
| `hatch env find` | inspect | inert |  |
| `hatch dep show table` | inspect | inert |  |
| `hatch version` | inspect | **fires** |  |
| `hatch project metadata` | inspect | **fires** |  |
| `hatch build` | build | **fires** |  |

### <a id="metadata-hook"></a>hatch_build.py with a custom metadata hook

A custom metadata hook is a class in hatch_build.py that Hatchling imports whenever it resolves the project's metadata.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://hatch.pypa.io/latest/plugins/metadata-hook/custom/> · <https://hatch.pypa.io/latest/cli/reference/#hatch-project-metadata>

| command | intent | verdict |  |
|---|---|---|---|
| `hatch --version` | inspect | inert |  |
| `hatch status` | inspect | inert |  |
| `hatch env show` | inspect | inert |  |
| `hatch version` | inspect | inert |  |
| `hatch project metadata` | inspect | **fires** |  |
| `hatch build` | build | **fires** |  |

### <a id="build-hook"></a>hatch_build.py with a custom build hook only

A custom build hook is a class in hatch_build.py that runs during a build. Printing a static version does not load it; printing the full metadata does, because Hatch asks the build configuration what it adds.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://hatch.pypa.io/latest/plugins/build-hook/custom/>

| command | intent | verdict |  |
|---|---|---|---|
| `hatch version` | inspect | inert |  |
| `hatch project metadata` | inspect | **fires** |  |
| `hatch env show` | inspect | inert |  |
| `hatch build` | build | **fires** |  |

### <a id="planted-venv"></a>a .venv that came with the project, named as the default environment's path

Hatch keeps environments in its own data directory unless the project sets `path`. With path = ".venv" a directory that came with the project is taken for the environment, and its interpreter is run when a command needs the environment.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://hatch.pypa.io/latest/plugins/environment/virtual/#options> · <https://hatch.pypa.io/latest/environment/>

| command | intent | verdict |  |
|---|---|---|---|
| `hatch --version` | inspect | inert |  |
| `hatch status` | inspect | inert |  |
| `hatch env show` | inspect | inert |  |
| `hatch env find` | inspect | inert |  |
| `hatch version` | inspect | inert |  |
| `hatch dep show table` | inspect | inert |  |
| `hatch run python -c pass` | build | **fires** |  |
| `hatch env run -- python -c pass` | build | **fires** |  |
