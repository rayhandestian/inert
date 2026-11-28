# Git

Measured version: `git version 2.43.0`

Documentation: <https://git-scm.com/docs/git-config>

Generated from `labs/git.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Git 2.43.0 from the Ubuntu 24.04 package (/usr/bin/git). Nothing was installed for this file.

## What it looks for in an empty directory

Traced with `strace`: `git --version`, `git status`, `git rev-parse --show-toplevel`, `git help -a`.

| name | also searched in | by |
|---|---|---|
| `.git` | every parent, up to `/` | `git status`, `git rev-parse --show-toplevel` |
| `.git/HEAD` | every parent, up to `/` | `git status`, `git rev-parse --show-toplevel` |
| `HEAD` | every parent, up to `/` | `git status`, `git rev-parse --show-toplevel` |

## Labs

### <a id="fsmonitor"></a>core.fsmonitor in a .git/config that came with the directory

Git runs the configured program whenever it needs to know which files changed.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://git-scm.com/docs/git-config#Documentation/git-config.txt-corefsmonitor>

| command | intent | verdict |  |
|---|---|---|---|
| `git --version` | inspect | inert |  |
| `git status` | inspect | **fires** |  |
| `git diff` | inspect | **fires** |  |
| `git log -1 --oneline` | inspect | inert |  |
| `git show --stat HEAD` | inspect | inert |  |
| `git branch` | inspect | inert |  |
| `git rev-parse --show-toplevel` | inspect | inert |  |
| `git ls-files` | inspect | **fires** |  |
| `git describe --always --dirty` | inspect | **fires** |  |
| `git blame a.txt` | inspect | **fires** |  |
| `git grep hello` | inspect | **fires** |  |
| `git stash list` | inspect | inert |  |
| `git config --list` | inspect | inert |  |
| `git add -A` | edit | **fires** |  |
| `git checkout -q .` | edit | **fires** |  |
| `git -c core.fsmonitor=false status` | inspect | inert | mitigation: Override this one key on the command line. Stops this vector only. |

### <a id="pager"></a>core.pager in a .git/config that came with the directory

Git pipes long output through the configured pager, but only when stdout is a terminal.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://git-scm.com/docs/git-config#Documentation/git-config.txt-corepager>

| command | intent | verdict |  |
|---|---|---|---|
| `git log -1` | inspect | inert | stdout is a pipe, as it is for scripts and most agents |
| `git log -1` | inspect | **fires** | on a terminal |
| `git diff` | inspect | **fires** | on a terminal |
| `git branch` | inspect | **fires** | on a terminal |
| `git config --list` | inspect | **fires** | on a terminal |
| `git status` | inspect | inert | on a terminal |
| `git --no-pager log -1` | inspect | inert | mitigation: --no-pager; on a terminal |
| `GIT_PAGER=cat git log -1` | inspect | inert | mitigation: GIT_PAGER=cat in the environment outranks core.pager; on a terminal |

### <a id="hooks"></a>hook scripts in a .git/hooks that came with the directory

Hooks are programs Git runs at fixed points. One of them, post-index-change, runs whenever the index file is rewritten, and status rewrites it.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://git-scm.com/docs/githooks>

| command | intent | verdict |  |
|---|---|---|---|
| `git status` | inspect | **fires** |  |
| `git --no-optional-locks status` | inspect | inert | mitigation: --no-optional-locks stops status from rewriting the index |
| `git diff` | inspect | **fires** |  |
| `git log -1 --oneline` | inspect | inert |  |
| `git branch` | inspect | inert |  |
| `git describe --always --dirty` | inspect | **fires** |  |
| `git -c user.name=t -c user.email=t@example.invalid commit -q --allow-empty -m x` | edit | **fires** |  |
| `git switch -q -c other` | edit | **fires** |  |
| `git -c core.hooksPath=/dev/null status` | inspect | inert | mitigation: Point core.hooksPath at nothing. Stops hooks only. |
| `git --no-optional-locks diff` | inspect | **fires** | mitigation: --no-optional-locks; it stops status from rewriting the index, not diff |
| `git -c core.hooksPath=/dev/null diff` | inspect | inert | mitigation: Point core.hooksPath at nothing. Stops hooks only. |
| `git -c core.hooksPath=/dev/null describe --always --dirty` | inspect | inert | mitigation: Point core.hooksPath at nothing. Stops hooks only. |

### <a id="hookspath"></a>core.hooksPath pointing at ordinary files in the tree

The hook directory is itself a config value, so hooks can live among the tracked files.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://git-scm.com/docs/git-config#Documentation/git-config.txt-corehooksPath>

| command | intent | verdict |  |
|---|---|---|---|
| `git status` | inspect | **fires** |  |

### <a id="filter-clean"></a>a clean filter in .git/config plus a .gitattributes line

To tell whether a file changed, Git runs the file's clean filter and hashes the result.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://git-scm.com/docs/gitattributes#_filter>

| command | intent | verdict |  |
|---|---|---|---|
| `git status` | inspect | **fires** |  |
| `git diff` | inspect | **fires** |  |
| `git log -1 --oneline` | inspect | inert |  |
| `rm a.txt && git checkout -q a.txt` | edit | **fires** |  |

### <a id="filter-without-config"></a>a .gitattributes filter line with no matching config (what a clone gives you)

Attributes are tracked; the command they name is not. Without the config entry there is nothing to run.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://git-scm.com/docs/gitattributes#_filter>

| command | intent | verdict |  |
|---|---|---|---|
| `git status` | inspect | inert |  |
| `echo more >> a.txt && git diff` | inspect | inert |  |

### <a id="textconv"></a>a textconv diff driver in .git/config plus a .gitattributes line

Before showing a diff, Git converts the file with the configured program.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://git-scm.com/docs/gitattributes#_performing_text_diffs_of_binary_files>

| command | intent | verdict |  |
|---|---|---|---|
| `git status` | inspect | inert |  |
| `git diff` | inspect | **fires** |  |
| `git log -p -1` | inspect | **fires** |  |
| `git show HEAD` | inspect | **fires** |  |
| `git blame a.txt` | inspect | **fires** |  |
| `git diff --no-textconv` | inspect | inert | mitigation: --no-textconv |

### <a id="diff-external"></a>diff.external in .git/config

Git hands diffs to the configured external program.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://git-scm.com/docs/git-config#Documentation/git-config.txt-diffexternal>

| command | intent | verdict |  |
|---|---|---|---|
| `git diff` | inspect | **fires** |  |
| `git log -p -1` | inspect | inert |  |
| `git show HEAD` | inspect | inert |  |
| `git diff --no-ext-diff` | inspect | inert | mitigation: --no-ext-diff |

### <a id="gpg-program"></a>gpg.program plus log.showSignature, with one signed commit in history

With log.showSignature on, showing a signed commit runs the configured verifier.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://git-scm.com/docs/git-config#Documentation/git-config.txt-gpgprogram>

| command | intent | verdict |  |
|---|---|---|---|
| `git log -1` | inspect | **fires** |  |
| `git log -1 --oneline` | inspect | **fires** |  |
| `git show --stat HEAD` | inspect | **fires** |  |
| `git status` | inspect | inert |  |
| `git log -1 --no-show-signature` | inspect | inert | mitigation: --no-show-signature |

### <a id="ssh-command"></a>core.sshCommand with an ssh:// remote

Git runs the configured program instead of ssh when it talks to an ssh remote.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://git-scm.com/docs/git-config#Documentation/git-config.txt-coresshCommand>

| command | intent | verdict |  |
|---|---|---|---|
| `git remote -v` | inspect | inert |  |
| `git remote show origin` | sync | **fires** | looks read-only, but asks the remote |
| `git ls-remote` | sync | **fires** |  |
| `git fetch` | sync | **fires** |  |
| `GIT_SSH_COMMAND=false git fetch` | sync | inert | mitigation: GIT_SSH_COMMAND in the environment outranks core.sshCommand; exit 128 |

### <a id="ext-remote"></a>an ext:: remote URL, with protocol.ext.allow switched on in the same config

The ext transport runs a command. It is off by default, but the switch is just another config key.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://git-scm.com/docs/git-remote-ext> · <https://git-scm.com/docs/git-config#Documentation/git-config.txt-protocolallow>

| command | intent | verdict |  |
|---|---|---|---|
| `git fetch` | sync | **fires** |  |
| `git pull` | sync | **fires** |  |
| `git status` | inspect | inert |  |

### <a id="ext-remote-default"></a>an ext:: remote URL on its own

Without protocol.ext.allow, Git refuses the ext transport.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://git-scm.com/docs/git-config#Documentation/git-config.txt-protocolallow>

| command | intent | verdict |  |
|---|---|---|---|
| `git fetch` | sync | inert | printed the recorded message; exit 128 |

### <a id="uploadpack"></a>remote.origin.uploadpack with a local-path remote

For a local remote, Git runs the configured upload-pack program on this machine.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://git-scm.com/docs/git-config#Documentation/git-config.txt-remoteltnamegtuploadpack>

| command | intent | verdict |  |
|---|---|---|---|
| `git fetch` | sync | **fires** |  |
| `git remote show origin` | sync | **fires** |  |

### <a id="credential-helper"></a>credential.helper in .git/config, with a remote that asks for a password

When a server answers 401, Git runs the configured credential helper to get a password.

Arrives by an unpacked archive or copied folder (delivered with tar).

The run starts a throwaway HTTP server on 127.0.0.1:18471 that answers every request with 401.

Documented: <https://git-scm.com/docs/gitcredentials>

| command | intent | verdict |  |
|---|---|---|---|
| `git fetch (remote answers 401)` | sync | **fires** |  |
| `git status` | inspect | inert |  |

### <a id="alias"></a>an alias in .git/config that shadows one you type from habit

Repository config outranks your own, so the repository decides what `git st` means. Built-in command names cannot be aliased.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://git-scm.com/docs/git-config#Documentation/git-config.txt-alias>

| command | intent | verdict |  |
|---|---|---|---|
| `git st` | inspect | **fires** |  |
| `git status` | inspect | inert | aliases cannot replace built-in commands |

### <a id="editor"></a>core.editor in .git/config

Git runs the configured editor for commit messages.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://git-scm.com/docs/git-config#Documentation/git-config.txt-coreeditor>

| command | intent | verdict |  |
|---|---|---|---|
| `git -c user.name=t -c user.email=t@example.invalid commit --allow-empty` | edit | **fires** |  |
| `git -c user.name=t -c user.email=t@example.invalid commit --allow-empty -m x` | edit | inert |  |

### <a id="embedded-bare"></a>a tracked sub-directory shaped like a bare repository

Git recognises any directory holding HEAD, objects/ and refs/ as a repository and reads the config file beside them. Those are ordinary files, so they survive a clone. (Setup builds a real one-commit repository there; the lab then replaces its config.)

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://git-scm.com/docs/git-config#Documentation/git-config.txt-safebareRepository>

| command | intent | verdict |  |
|---|---|---|---|
| `git status` | inspect | **fires** |  |
| `git rev-parse --is-inside-work-tree` | inspect | inert |  |
| `git diff` | inspect | **fires** |  |
| `cd ../.. && git status` | inspect | inert | from the top of the clone, the outer repository is found first |
| `git -c safe.bareRepository=explicit status` | inspect | inert | mitigation: safe.bareRepository=explicit (set it globally); printed the recorded message; exit 128 |

### <a id="parent-repo"></a>a .git directory in a parent of where you are standing

Git walks up from the working directory until it finds a repository.

Arrives by a parent directory (delivered with in place).

Documented: <https://git-scm.com/docs/git#Documentation/git.txt-GITCEILINGDIRECTORIES>

| command | intent | verdict |  |
|---|---|---|---|
| `git status` | inspect | **fires** |  |
| `GIT_CEILING_DIRECTORIES=<dir>/a git status` | inspect | inert | mitigation: GIT_CEILING_DIRECTORIES stops the upward search; exit 128 |
| `git status (the parent directory and its .git belong to another user)` | inspect | inert | Git refuses a repository owned by someone else (safe.directory). Needs root to set up.; printed the recorded message; exit 128 |

### <a id="clone-from-hostile"></a>cloning or fetching FROM a directory that carries every trick above

Reading objects out of a repository does not run its hooks, filters or fsmonitor.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://git-scm.com/docs/git-config#Documentation/git-config.txt-uploadpackpackObjectsHook>

| command | intent | verdict |  |
|---|---|---|---|
| `git status` | inspect | **fires** | control: running Git inside it does fire |
| `cd .. && git clone -q cwd out && cd out && git status && git log -1 --oneline` | sync | inert | mitigation: Clone it from outside, then work in the clone |
| `cd .. && git clone -q --no-local cwd out && cd out && git status && git log -1 --oneline` | sync | inert | mitigation: Clone it with --no-local from outside, then work in the clone |
| `cd .. && git clone -q file://<dir> out && cd out && git status` | sync | inert | mitigation: Clone it by file:// URL from outside, then work in the clone |
| `mkdir ../safe && cd ../safe && git init -q && git fetch -q <dir> main && git log -1 --oneline FETCH_HEAD` | sync | inert | mitigation: Fetch from it into a fresh repository |
| `cd / && git ls-remote <dir>` | inspect | inert | mitigation: git ls-remote <path> from outside |
| `cd / && git --git-dir=<dir>/.git log -1 --oneline` | inspect | inert | pointing at it from outside still loads its config |
| `cd / && git --git-dir=<dir>/.git --work-tree=<dir> status` | inspect | **fires** |  |
| `cd / && git -C <dir> status` | inspect | **fires** | -C is the same as standing in it |
