# PDM

Measured version: `PDM, version 2.29.7`

Documentation: <https://pdm-project.org/latest/>

Generated from `labs/pdm.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Installed with `uv tool install pdm`. Every run has the update check off and the proxy variables pointed at a closed port, so nothing can be downloaded; the fixtures have no dependencies. PDM keeps its cache and configuration under the empty HOME of the run and creates environments inside the project directory. The planted interpreters log the canary and exit 1 on purpose (see labs/uv.toml for why they must not hand over to a real Python). Not measured: [tool.pdm] plugins, which `pdm install --plugins` downloads into .pdm-plugins/.

Every run has these variables set: `HTTPS_PROXY=http://127.0.0.1:9`, `HTTP_PROXY=http://127.0.0.1:9`, `NO_PROXY=`, `PDM_CHECK_UPDATE=false`, `TMPDIR=$HOME`, `http_proxy=http://127.0.0.1:9`, `https_proxy=http://127.0.0.1:9`, `no_proxy=`.

## What it looks for in an empty directory

Traced with `strace`: `pdm --version`, `pdm info`, `pdm list`, `pdm config`.

| name | also searched in | by |
|---|---|---|
| `.pdm-plugins` | this directory only | `pdm info`, `pdm list`, `pdm config` |
| `.pdm.toml` | this directory only | `pdm --version`, `pdm info`, `pdm list`, `pdm config` |
| `pdm.lock` | this directory only | `pdm info`, `pdm list`, `pdm config` |
| `pdm.toml` | this directory only | `pdm --version`, `pdm info`, `pdm list`, `pdm config` |
| `pylock.toml` | this directory only | `pdm info`, `pdm list`, `pdm config` |
| `pyproject.toml` | every parent, up to `/` | `pdm --version`, `pdm info`, `pdm list`, `pdm config` |

## Labs

### <a id="planted-venv"></a>a .venv directory that came with the project: pyvenv.cfg and a bin/python that is a script

With python.use_venv on (the default) PDM adopts an existing .venv in the project root as the project's environment and runs its interpreter to identify it.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://pdm-project.org/latest/usage/venv/> · <https://pdm-project.org/latest/reference/configuration/>

| command | intent | verdict |  |
|---|---|---|---|
| `pdm --version` | inspect | inert |  |
| `pdm config` | inspect | inert |  |
| `pdm info` | inspect | **fires** |  |
| `pdm list` | inspect | **fires** |  |
| `pdm venv list` | inspect | inert |  |
| `pdm install` | sync | **fires** |  |
| `pdm run python -c pass` | build | **fires** |  |
| `PDM_USE_VENV=false pdm info` | inspect | inert | mitigation: PDM_USE_VENV=false (python.use_venv off) |
| `PDM_USE_VENV=false pdm list` | inspect | inert | mitigation: PDM_USE_VENV=false (python.use_venv off) |

### <a id="ancestor-venv"></a>pyproject.toml and a .venv in a parent directory

PDM walks up from the working directory to find the project root, and uses the .venv it finds there.

Arrives by a parent directory (delivered with in place).

Documented: <https://pdm-project.org/latest/usage/venv/> · <https://pdm-project.org/latest/reference/configuration/>

| command | intent | verdict |  |
|---|---|---|---|
| `pdm info` | inspect | **fires** |  |
| `pdm list` | inspect | **fires** |  |
| `PDM_USE_VENV=false pdm info` | inspect | inert | mitigation: PDM_USE_VENV=false (python.use_venv off) |

### <a id="pdm-python-file"></a>a .pdm-python file that names an interpreter inside the tree

.pdm-python records the interpreter chosen with `pdm use`. It is meant to stay out of version control, but nothing stops a project from shipping one; PDM runs the file it names to check that it is a usable Python. The file name has to look like a Python interpreter.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://pdm-project.org/latest/usage/project/#working-with-version-control> · <https://pdm-project.org/latest/usage/venv/>

| command | intent | verdict |  |
|---|---|---|---|
| `pdm --version` | inspect | inert |  |
| `pdm config` | inspect | inert |  |
| `pdm info` | inspect | **fires** |  |
| `pdm list` | inspect | **fires** |  |
| `pdm install` | sync | **fires** |  |
| `pdm run python -c pass` | build | **fires** |  |
| `PDM_IGNORE_SAVED_PYTHON=1 pdm info` | inspect | inert | mitigation: PDM_IGNORE_SAVED_PYTHON=1 |
| `PDM_IGNORE_SAVED_PYTHON=1 pdm list` | inspect | inert | mitigation: PDM_IGNORE_SAVED_PYTHON=1 |

### <a id="script-hooks"></a>pyproject.toml with [tool.pdm.scripts] hooks (pre_install, post_install, pre_lock, post_lock)

Scripts whose names match a PDM lifecycle event run automatically at that event.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://pdm-project.org/latest/usage/scripts/#hook-scripts> · <https://pdm-project.org/latest/usage/hooks/>

| command | intent | verdict |  |
|---|---|---|---|
| `pdm --version` | inspect | inert |  |
| `pdm info` | inspect | inert |  |
| `pdm list` | inspect | inert |  |
| `pdm run --list` | inspect | inert | lists the scripts |
| `pdm lock` | edit | **fires** |  |
| `pdm install` | sync | **fires** |  |
| `pdm run lint` | build | **fires** |  |
| `pdm install --skip=:all` | sync | inert | mitigation: --skip=:all |
| `pdm lock --skip=:all` | edit | inert | mitigation: --skip=:all |

### <a id="in-tree-backend"></a>a project whose build backend is a module in the tree

A project with a [build-system] table is a library: `pdm install` installs the project itself in editable mode, which calls its build backend, and `pdm build` builds it. `pdm show` without a package name prints the project's own metadata, which PDM also gets from the backend.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://pdm-project.org/latest/reference/build/> · <https://pdm-project.org/latest/usage/dependency/> · <https://peps.python.org/pep-0517/#in-tree-build-backends>

| command | intent | verdict |  |
|---|---|---|---|
| `pdm --version` | inspect | inert |  |
| `pdm info` | inspect | inert |  |
| `pdm list` | inspect | inert |  |
| `pdm show` | inspect | **fires** | prints the project's own metadata |
| `pdm lock` | edit | inert |  |
| `pdm install` | sync | **fires** |  |
| `pdm build` | build | **fires** |  |
| `pdm install --no-self` | sync | inert | mitigation: --no-self: do not install the project itself |

### <a id="in-tree-backend-dynamic"></a>the same project with dynamic = ["version"]

Checks whether a dynamic version changes which commands call the backend. It does not: `pdm show` calls it either way, and `pdm lock`, `pdm info` and `pdm list` do not.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://pdm-project.org/latest/reference/build/> · <https://peps.python.org/pep-0517/#in-tree-build-backends>

| command | intent | verdict |  |
|---|---|---|---|
| `pdm info` | inspect | inert |  |
| `pdm list` | inspect | inert |  |
| `pdm show` | inspect | **fires** |  |
| `pdm lock` | edit | inert |  |
| `pdm install` | sync | **fires** |  |
| `pdm install --no-self` | sync | inert | mitigation: --no-self |
