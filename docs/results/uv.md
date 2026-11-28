# uv

Measured version: `uv 0.11.32 (x86_64-unknown-linux-gnu)`

Documentation: <https://docs.astral.sh/uv/>

Generated from `labs/uv.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

uv 0.11 as found on the machine (standalone binary in ~/.local/bin). Every run has UV_OFFLINE=1 and UV_PYTHON_DOWNLOADS=never so that nothing is downloaded; the interpreters uv finds are the ones on PATH. The build-backend labs use a backend with no requirements, so no package index is needed. uvx / `uv tool run` is probed only (it would have to download the tool). The planted interpreters log the canary and then exit 1 on purpose. Do not make them hand over to a real Python: uv would then take that Python's own installation for the project environment, and `uv sync` would uninstall whatever is not in the lock file from it.

Every run has these variables set: `UV_OFFLINE=1`, `UV_PYTHON_DOWNLOADS=never`.

## What it looks for in an empty directory

Traced with `strace`: `uv --version`, `uv python list`, `uv python find`, `uv tool list`, `uv pip list`, `uv tree`, `uvx ruff --version`.

| name | also searched in | by |
|---|---|---|
| `.python-version` | every parent, up to `/` | `uv python find` |
| `.python-versions` | every parent, up to `/` | `uv python find` |
| `.venv` | every parent, up to `/` | `uv python find`, `uv pip list` |
| `pyproject.toml` | every parent, up to `/` | `uv python list`, `uv python find`, `uv pip list`, `uv tree` |
| `pyvenv.cfg` | every parent, up to `/` | `uv python find`, `uv pip list` |
| `setup.cfg` | this directory only | `uv python list`, `uv python find`, `uv pip list`, `uvx ruff --version` |
| `uv.toml` | every parent, up to `/` | `uv python list`, `uv python find`, `uv pip list`, `uv tree` |

## Labs

### <a id="planted-venv"></a>a .venv directory that came with the project: pyvenv.cfg and a bin/python that is a script

uv treats ./.venv as the environment to use and runs its bin/python to ask for its version and paths. A script with the executable bit survives a clone.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.astral.sh/uv/pip/environments/#discovery-of-python-environments> · <https://docs.astral.sh/uv/concepts/projects/config/#project-environment-path>

| command | intent | verdict |  |
|---|---|---|---|
| `uv --version` | inspect | inert |  |
| `uv python list` | inspect | inert |  |
| `uv tool list` | inspect | inert |  |
| `uv python find` | inspect | **fires** |  |
| `uv pip list` | inspect | **fires** |  |
| `uv pip freeze` | inspect | **fires** |  |
| `uv pip check` | inspect | **fires** |  |
| `uv tree` | inspect | **fires** |  |
| `uv lock` | edit | **fires** |  |
| `uv sync` | sync | **fires** |  |
| `uv run python -c pass` | build | **fires** |  |
| `uv pip list --system` | inspect | inert | mitigation: --system (uv pip only): use the system interpreter |
| `uv pip list --python /usr/local/bin/python3` | inspect | inert | mitigation: --python <path> (uv pip only) |
| `uv python find --system` | inspect | inert | mitigation: --system |
| `uv tree --python /usr/local/bin/python3` | inspect | **fires** | mitigation: --python <path> |
| `UV_PROJECT_ENVIRONMENT='$HOME/env' uv tree` | inspect | inert | mitigation: UV_PROJECT_ENVIRONMENT=<a path outside the project> |
| `UV_PROJECT_ENVIRONMENT='$HOME/env' uv sync` | sync | inert | mitigation: UV_PROJECT_ENVIRONMENT=<a path outside the project> |
| `UV_PROJECT_ENVIRONMENT='$HOME/env' uv run python -c pass` | build | inert | mitigation: UV_PROJECT_ENVIRONMENT=<a path outside the project> |
| `uv run --no-project python -c pass` | build | **fires** | mitigation: --no-project; ignores pyproject.toml, still uses ./.venv |
| `uv run --isolated python -c pass` | build | **fires** | mitigation: --isolated |
| `uv run --no-sync python -c pass` | build | **fires** | mitigation: --no-sync |

### <a id="planted-venv-no-project"></a>the same .venv with no pyproject.toml beside it

The pip interface and `uv run` use ./.venv whether or not the directory is a project.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.astral.sh/uv/pip/environments/#discovery-of-python-environments>

| command | intent | verdict |  |
|---|---|---|---|
| `uv --version` | inspect | inert |  |
| `uv python find` | inspect | **fires** |  |
| `uv pip list` | inspect | **fires** |  |
| `uv run python -c pass` | build | **fires** |  |
| `uv tree` | inspect | inert | printed the recorded message; exit 2 |

### <a id="ancestor-venv"></a>a .venv in a parent directory

uv looks for .venv in the working directory and then in each parent.

Arrives by a parent directory (delivered with in place).

Documented: <https://docs.astral.sh/uv/pip/environments/#discovery-of-python-environments>

| command | intent | verdict |  |
|---|---|---|---|
| `uv python find` | inspect | **fires** |  |
| `uv pip list` | inspect | **fires** |  |
| `uv run python -c pass` | build | **fires** |  |
| `uv pip list --system` | inspect | inert | mitigation: --system |

### <a id="python-version-path"></a>a .python-version file that holds a path to a script in the tree

A .python-version file holds a Python request, and a request may be a path to an executable. `uv python pin ./py` writes exactly this file. uv runs the executable to ask what it is.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.astral.sh/uv/concepts/python-versions/#requesting-a-version> · <https://docs.astral.sh/uv/concepts/python-versions/#python-version-files>

| command | intent | verdict |  |
|---|---|---|---|
| `uv --version` | inspect | inert |  |
| `uv python list` | inspect | inert |  |
| `uv tool list` | inspect | inert |  |
| `uv python find` | inspect | **fires** |  |
| `uv python pin` | inspect | inert | prints the current pin |
| `uv venv '$HOME/venv'` | edit | **fires** |  |
| `uv run python -c pass` | build | **fires** |  |
| `uv python find 3.13` | inspect | inert | mitigation: name the interpreter yourself: an explicit request outranks the file |
| `uv python find --no-config` | inspect | inert | mitigation: --no-config |
| `uv run --python /usr/local/bin/python3 python -c pass` | build | inert | mitigation: --python <path> |
| `uv run --no-config python -c pass` | build | inert | mitigation: --no-config |

### <a id="ancestor-python-version"></a>a .python-version with a path, in a parent directory

uv searches the parent directories for a .python-version file.

Arrives by a parent directory (delivered with in place).

Documented: <https://docs.astral.sh/uv/concepts/python-versions/#python-version-files>

| command | intent | verdict |  |
|---|---|---|---|
| `uv python find` | inspect | **fires** |  |
| `uv run python -c pass` | build | **fires** |  |

### <a id="in-tree-backend"></a>a project whose build backend is a module in the tree, with static metadata

A project with a [build-system] table is installed into its environment, which means building it with its backend. Name and version are written in pyproject.toml, so locking does not need the backend.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.astral.sh/uv/concepts/projects/config/#build-systems> · <https://docs.astral.sh/uv/concepts/projects/sync/> · <https://peps.python.org/pep-0517/#in-tree-build-backends>

| command | intent | verdict |  |
|---|---|---|---|
| `uv --version` | inspect | inert |  |
| `uv python list` | inspect | inert |  |
| `uv tool list` | inspect | inert |  |
| `uv tree` | inspect | inert |  |
| `uv export` | inspect | inert |  |
| `uv lock` | edit | inert |  |
| `uv sync` | sync | **fires** |  |
| `uv pip install . (after uv venv)` | sync | **fires** |  |
| `uv pip install --dry-run . (after uv venv)` | sync | inert |  |
| `uv run python -c pass` | build | **fires** | uv run syncs the project first |
| `uv build` | build | **fires** |  |
| `uv sync --no-install-project` | sync | inert | mitigation: --no-install-project |
| `uv sync --no-build` | sync | inert | mitigation: --no-build: uv refuses instead of building; printed the recorded message; exit 2 |
| `uv pip install --no-build . (after uv venv)` | sync | inert | mitigation: --no-build; printed the recorded message; exit 2 |
| `uv run --no-sync python -c pass` | build | inert | mitigation: --no-sync |
| `uv run --no-project python -c pass` | build | inert | mitigation: --no-project |

### <a id="in-tree-backend-dynamic"></a>the same project with dynamic = ["version"] and no uv.lock

When part of the metadata is dynamic, only the build backend can say what it is. Without a lock file in the tree, every command that needs one has to call the backend to make it, listing the dependency tree included.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.astral.sh/uv/concepts/projects/config/#build-systems> · <https://docs.astral.sh/uv/concepts/projects/sync/> · <https://peps.python.org/pep-0517/#in-tree-build-backends>

| command | intent | verdict |  |
|---|---|---|---|
| `uv --version` | inspect | inert |  |
| `uv tree` | inspect | **fires** |  |
| `uv export` | inspect | **fires** |  |
| `uv lock` | edit | **fires** |  |
| `uv sync` | sync | **fires** |  |
| `uv run python -c pass` | build | **fires** |  |
| `uv sync --no-install-project` | sync | **fires** | mitigation: --no-install-project; the project is not installed, but it still has to be locked |
| `uv tree --no-build` | inspect | inert | mitigation: --no-build; exit 1 |
| `uv run --no-project python -c pass` | build | inert | mitigation: --no-project |

### <a id="in-tree-backend-dynamic-locked"></a>the same dynamic project with its uv.lock checked in

With an up-to-date lock file in the tree, listing, exporting and checking do not call the backend. Installing the project still does, and --frozen does not change that.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.astral.sh/uv/concepts/projects/config/#build-systems> · <https://docs.astral.sh/uv/concepts/projects/sync/> · <https://peps.python.org/pep-0517/#in-tree-build-backends> · <https://docs.astral.sh/uv/concepts/projects/sync/#automatic-lock-and-sync>

| command | intent | verdict |  |
|---|---|---|---|
| `uv tree` | inspect | inert |  |
| `uv export` | inspect | inert |  |
| `uv lock --check` | check | inert |  |
| `uv sync` | sync | **fires** |  |
| `uv tree --frozen` | inspect | inert | mitigation: --frozen |
| `uv export --frozen` | inspect | inert | mitigation: --frozen |
| `uv sync --frozen --no-install-project` | sync | inert | mitigation: --frozen --no-install-project |
| `uv sync --frozen` | sync | **fires** | mitigation: --frozen; the lock file is not checked, but the project is still built to install it |
