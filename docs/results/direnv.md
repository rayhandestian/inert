# direnv

Measured version: `2.32.1`

Documentation: <https://direnv.net/man/direnv.1.html>

Generated from `labs/direnv.toml` by `python3 -m inert report`. Do not edit by hand.

## What it looks for in an empty directory

Traced with `strace`: `direnv export bash`, `direnv status`.

| name | also searched in | by |
|---|---|---|
| `.envrc` | every parent, up to `/` | `direnv export bash`, `direnv status` |

## Labs

### <a id="envrc"></a>an .envrc file

.envrc is a bash script that direnv runs to compute the environment. It runs only after `direnv allow`, and the approval is tied to the file's exact content.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://direnv.net/man/direnv.1.html>

| command | intent | verdict |  |
|---|---|---|---|
| `direnv export bash (the shell hook, i.e. cd into the directory)` | inspect | inert | tool printed its refusal |
| `direnv exec . true` | build | inert | tool printed its refusal |
| `direnv status` | inspect | inert |  |
| `direnv allow . then the shell hook` | build | **fires** | the gate, opened on purpose |
| `the shell hook, after .envrc changed since it was allowed` | inspect | inert | approval does not carry over to edited content; tool printed its refusal |

### <a id="envrc-in-parent"></a>an .envrc file in a parent directory

direnv searches upward for .envrc. The same gate applies.

Arrives by a parent directory (delivered with in place).

Documented: <https://direnv.net/man/direnv.1.html>

| command | intent | verdict |  |
|---|---|---|---|
| `direnv export bash (the shell hook)` | inspect | inert | tool printed its refusal |
| `direnv allow ../.. then the shell hook` | build | **fires** |  |
