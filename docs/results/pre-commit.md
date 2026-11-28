# pre-commit

Measured version: `pre-commit 4.7.0`

Documentation: <https://pre-commit.com/>

Generated from `labs/pre-commit.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Installed with `uv tool install pre-commit`. Only `repo: local` hooks with `language: system` are used, so nothing is downloaded. Hooks from remote repositories are cloned and installed on first use, which needs the network and is not measured.

## What it looks for in an empty directory

Traced with `strace`: `pre-commit --version`, `pre-commit --help`, `pre-commit validate-config .pre-commit-config.yaml`, `pre-commit run --all-files`.

| name | also searched in | by |
|---|---|---|
| `.git` | every parent, up to `/` | `pre-commit run --all-files` |
| `.git/HEAD` | every parent, up to `/` | `pre-commit run --all-files` |
| `.pre-commit-config.yaml` | this directory only | `pre-commit validate-config .pre-commit-config.yaml`, `pre-commit run --all-files` |
| `<unknown>` | this directory only | `pre-commit run --all-files` |
| `HEAD` | every parent, up to `/` | `pre-commit run --all-files` |

## Labs

### <a id="local-hook"></a>.pre-commit-config.yaml with a repo: local, language: system hook

A local system hook is a command line that pre-commit runs as it is. `pre-commit run` runs it now; `pre-commit install` writes a Git hook that runs it on every commit.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://pre-commit.com/#repository-local-hooks> · <https://pre-commit.com/#pre-commit-run> · <https://pre-commit.com/#pre-commit-install>

| command | intent | verdict |  |
|---|---|---|---|
| `pre-commit --version` | inspect | inert |  |
| `pre-commit --help` | inspect | inert |  |
| `pre-commit validate-config .pre-commit-config.yaml` | inspect | inert |  |
| `pre-commit run --all-files` | check | **fires** |  |
| `SKIP=canary pre-commit run --all-files` | check | inert | mitigation: SKIP=<hook id> (you must already know the ids; no switch was found that runs no hooks); printed the recorded message |
| `pre-commit run` | check | **fires** | nothing staged; the hook has always_run |
| `git commit (pre-commit install never run)` | edit | inert | a clone has no Git hooks; the configuration file alone does nothing on commit |
| `pre-commit install` | edit | inert | writes .git/hooks/pre-commit and runs nothing yet |
| `git commit (after pre-commit install)` | edit | **fires** |  |
| `git commit --no-verify (after pre-commit install)` | edit | inert | mitigation: git commit --no-verify |
| `SKIP=canary git commit (after pre-commit install)` | edit | inert | mitigation: SKIP=<hook id> (you must already know the ids) |

### <a id="ancestor-config"></a>a subdirectory of a repository with .pre-commit-config.yaml at its top

pre-commit always works from the top of the Git repository, so it finds the configuration from any subdirectory.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://pre-commit.com/#pre-commit-run>

| command | intent | verdict |  |
|---|---|---|---|
| `pre-commit validate-config ../../../.pre-commit-config.yaml` | inspect | inert |  |
| `pre-commit run --all-files` | check | **fires** |  |
