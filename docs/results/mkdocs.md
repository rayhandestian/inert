# MkDocs

Measured version: `mkdocs, version 1.6.1 from /root/.local/share/uv/tools/mkdocs/lib/python3.14/site-packages/mkdocs (Python 3.14)`

Documentation: <https://www.mkdocs.org/user-guide/configuration/>

Generated from `labs/mkdocs.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Installed with `uv tool install mkdocs`. `mkdocs serve` and `mkdocs gh-deploy` load the configuration the same way as `build`; they are not run here because one starts a server and the other pushes.

## What it looks for in an empty directory

Traced with `strace`: `mkdocs --version`, `mkdocs --help`, `mkdocs get-deps`, `mkdocs build`.

| name | also searched in | by |
|---|---|---|
| `mkdocs.yaml` | this directory only | `mkdocs get-deps`, `mkdocs build` |
| `mkdocs.yml` | this directory only | `mkdocs get-deps`, `mkdocs build` |

## Labs

### <a id="hooks"></a>mkdocs.yml with hooks: [hook.py]

Hooks are Python scripts that MkDocs loads as plugins; the list is part of the configuration, so validating the configuration imports them.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://www.mkdocs.org/user-guide/configuration/#hooks>

| command | intent | verdict |  |
|---|---|---|---|
| `mkdocs --version` | inspect | inert |  |
| `mkdocs --help` | inspect | inert |  |
| `mkdocs build --help` | inspect | inert |  |
| `mkdocs get-deps` | inspect | inert | reads mkdocs.yml with its own loader and does not validate it |
| `mkdocs build -q` | build | **fires** |  |

### <a id="ancestor-config"></a>mkdocs.yml with hooks in a parent directory

MkDocs reads mkdocs.yml from the working directory only.

Arrives by a parent directory (delivered with in place).

Documented: <https://www.mkdocs.org/user-guide/cli/>

| command | intent | verdict |  |
|---|---|---|---|
| `mkdocs build -q` | build | inert | printed the recorded message; exit 1 |
| `cd <dir> && mkdocs build -q` | build | **fires** | control: fires where the file lives |
