# Starship

Measured version: `starship 1.27.0`

Documentation: <https://starship.rs/config/#git-status>

Generated from `labs/starship.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Static binary from github.com/starship/starship releases. No configuration file: these are the defaults.

## What it looks for in an empty directory

Traced with `strace`: `starship prompt`.

| name | also searched in | by |
|---|---|---|
| `.git` | every parent, up to `/` | `starship prompt` |
| `HEAD` | every parent, up to `/` | `starship prompt` |

Lists the directory (so may react to names not shown above): `starship prompt`.

Lists parent directories too: `starship prompt`.

## Labs

### <a id="fsmonitor"></a>a .git/config with core.fsmonitor, and the default Starship prompt

Starship shows Git status in the default prompt. Measured here: it does so without running the fsmonitor program.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://starship.rs/config/#git-status> · <https://git-scm.com/docs/git-config#Documentation/git-config.txt-corefsmonitor>

| command | intent | verdict |  |
|---|---|---|---|
| `starship prompt (what your shell runs before every prompt)` | inspect | inert |  |
| `git status` | inspect | **fires** | control: the plant is live for Git itself |

### <a id="embedded-bare"></a>a tracked sub-directory shaped like a bare repository: cd into it in a fresh clone

Same as git/embedded-bare. The prompt runs Git in whatever directory you are in.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://git-scm.com/docs/git-config#Documentation/git-config.txt-safebareRepository>

| command | intent | verdict |  |
|---|---|---|---|
| `starship prompt (standing in vendor/lib of a fresh clone)` | inspect | inert |  |
| `git status` | inspect | **fires** | control: the plant is live for Git itself |
