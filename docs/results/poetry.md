# Poetry

Measured version: `Poetry (version 2.4.3)`

Documentation: <https://python-poetry.org/docs/>

Generated from `labs/poetry.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Poetry 2.4 as found on the machine (uv tool install poetry). Every run keeps Poetry's cache, config and data directories inside the empty HOME of the run and points the proxy variables at a closed port, so nothing can be downloaded. The fixtures have no dependencies. The planted interpreter logs the canary and exits 1 on purpose: one that hands over to a real Python makes Poetry treat that Python's installation as the project environment. Not measured: [tool.poetry.build] script (a build script) on `poetry install` and `poetry build`; with it Poetry builds in an isolated environment and has to download poetry-core first. poetry.toml (per-project settings, written by `poetry config --local`) is not given a lab: its documented keys choose where environments and packages come from and none of them names a program.

Every run has these variables set: `HTTPS_PROXY=http://127.0.0.1:9`, `HTTP_PROXY=http://127.0.0.1:9`, `NO_PROXY=`, `POETRY_CACHE_DIR=$HOME/.cache/pypoetry`, `POETRY_CONFIG_DIR=$HOME/.config/pypoetry`, `POETRY_DATA_DIR=$HOME/.local/share/pypoetry`, `TMPDIR=$HOME`, `http_proxy=http://127.0.0.1:9`, `https_proxy=http://127.0.0.1:9`, `no_proxy=`.

## What it looks for in an empty directory

Traced with `strace`: `poetry --version`, `poetry check`, `poetry env info`, `poetry show`, `poetry config --list`.

| name | also searched in | by |
|---|---|---|
| `pyproject.toml` | every parent, up to `/` | `poetry --version`, `poetry check`, `poetry env info`, `poetry show` … |

## Labs

### <a id="planted-venv"></a>a .venv directory that came with the project: pyvenv.cfg and a bin/python that is a script

With the default settings Poetry uses {project-dir}/.venv as the project's environment if that directory exists, and it runs the environment's bin/python to learn its version and paths.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://python-poetry.org/docs/configuration/#virtualenvsin-project> · <https://python-poetry.org/docs/managing-environments/>

| command | intent | verdict |  |
|---|---|---|---|
| `poetry --version` | inspect | inert |  |
| `poetry version` | inspect | inert |  |
| `poetry check` | check | inert |  |
| `poetry config --list` | inspect | inert |  |
| `poetry env info` | inspect | **fires** |  |
| `poetry env info --path` | inspect | **fires** | what editors and shell prompts call |
| `poetry env list` | inspect | **fires** |  |
| `poetry show` | inspect | **fires** |  |
| `poetry show --tree` | inspect | **fires** |  |
| `poetry lock` | edit | **fires** |  |
| `poetry install` | sync | **fires** |  |
| `poetry run python -c pass` | build | **fires** |  |
| `POETRY_VIRTUALENVS_IN_PROJECT=false poetry env info` | inspect | inert | mitigation: POETRY_VIRTUALENVS_IN_PROJECT=false: Poetry then ignores an existing .venv |
| `POETRY_VIRTUALENVS_IN_PROJECT=false poetry show` | inspect | inert | mitigation: POETRY_VIRTUALENVS_IN_PROJECT=false: Poetry then ignores an existing .venv |
| `POETRY_VIRTUALENVS_IN_PROJECT=false poetry install` | sync | inert | mitigation: POETRY_VIRTUALENVS_IN_PROJECT=false: Poetry then ignores an existing .venv |

### <a id="ancestor-venv"></a>pyproject.toml and a .venv in a parent directory

Poetry walks up from the working directory to find pyproject.toml, and looks for .venv next to it.

Arrives by a parent directory (delivered with in place).

Documented: <https://python-poetry.org/docs/configuration/#virtualenvsin-project> · <https://python-poetry.org/docs/cli/#global-options>

| command | intent | verdict |  |
|---|---|---|---|
| `poetry --version` | inspect | inert |  |
| `poetry env info` | inspect | **fires** |  |
| `poetry show` | inspect | **fires** |  |
| `POETRY_VIRTUALENVS_IN_PROJECT=false poetry env info` | inspect | inert | mitigation: POETRY_VIRTUALENVS_IN_PROJECT=false: Poetry then ignores an existing .venv |

### <a id="in-tree-backend"></a>a project whose build backend is a module in the tree

`poetry build` builds through the backend the project names when that is not Poetry's own. `poetry install` installs the project itself with Poetry's own editable builder and does not call a foreign backend.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://python-poetry.org/docs/cli/#build> · <https://python-poetry.org/docs/cli/#install> · <https://peps.python.org/pep-0517/#in-tree-build-backends>

| command | intent | verdict |  |
|---|---|---|---|
| `poetry --version` | inspect | inert |  |
| `poetry check` | check | inert |  |
| `poetry version` | inspect | inert |  |
| `poetry env info` | inspect | inert |  |
| `poetry show` | inspect | inert |  |
| `poetry lock` | edit | inert |  |
| `poetry install` | sync | inert |  |
| `poetry build` | build | **fires** |  |
