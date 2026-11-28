# bash-completion

Measured version: `bash-completion 1:2.11-8`

Documentation: <https://github.com/scop/bash-completion>

Generated from `labs/bash-completion.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Ubuntu package bash-completion plus the completion script that ships with Git. Loaded with: source /usr/share/bash-completion/bash_completion. Every run has HISTFILE set to the empty string, so the interactive shell writes no history file.

Every run has these variables set: `HISTFILE=`.

## Labs

### <a id="make-tab"></a>a Makefile with a $(shell …) assignment, and Tab after `make `

To list targets, the completion runs `make -npq`. Make evaluates $(shell …) while it reads the Makefile, dry run or not.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://github.com/scop/bash-completion/blob/2.11/completions/make> · <https://www.gnu.org/software/make/manual/html_node/Shell-Function.html>

| command | intent | verdict |  |
|---|---|---|---|
| `make <Tab><Tab> (then Ctrl-C)` | inspect | **fires** | on a terminal |
| `make <Tab><Tab> (bash without bash-completion)` | inspect | inert | on a terminal; plain bash completes file names and runs nothing; exit 130 |
| `` make <Tab><Tab> (with `complete -o default make` in the rc file) `` | inspect | inert | mitigation: `complete -o default make` in ~/.bashrc, after bash-completion is loaded; on a terminal; exit 130 |
| `ls <Tab><Tab> (then Ctrl-C)` | inspect | inert | on a terminal; exit 130 |

### <a id="git-tab-fsmonitor"></a>a .git/config with core.fsmonitor, and Tab after git subcommands

Git's completion script asks Git itself for candidates. Listing files goes through the index, and reading the index consults fsmonitor.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://github.com/git/git/blob/master/contrib/completion/git-completion.bash> · <https://git-scm.com/docs/git-config#Documentation/git-config.txt-corefsmonitor>

| command | intent | verdict |  |
|---|---|---|---|
| `git <Tab><Tab>` | inspect | inert | on a terminal; exit 130 |
| `git checkout <Tab><Tab>` | inspect | inert | on a terminal; exit 130 |
| `git add <Tab><Tab>` | inspect | **fires** | on a terminal |
| `git diff <Tab><Tab>` | inspect | inert | on a terminal; exit 130 |
| `git rm <Tab><Tab>` | inspect | **fires** | on a terminal |

### <a id="git-tab-alias"></a>a .git/config alias, and Tab after `git `

The completion reads alias definitions with `git config` to offer them; reading a definition does not run it.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://github.com/git/git/blob/master/contrib/completion/git-completion.bash>

| command | intent | verdict |  |
|---|---|---|---|
| `git <Tab><Tab>` | inspect | inert | on a terminal; exit 130 |
| `git zz <Tab><Tab>` | inspect | inert | on a terminal; exit 130 |
| `git zz` | build | **fires** | control: the alias is live |

### <a id="configure-tab"></a>a ./configure script, and Tab after `./configure --`

To list options, the completion runs `./configure --help`.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://github.com/scop/bash-completion/blob/2.11/completions/configure>

| command | intent | verdict |  |
|---|---|---|---|
| `./configure --<Tab><Tab> (then Ctrl-C)` | build | **fires** | on a terminal; you were about to run it anyway, but it runs before you press Enter |

### <a id="git-tab-embedded-bare"></a>a tracked sub-directory shaped like a bare repository, and Tab after `git add `

Same as git/embedded-bare: inside that directory Git reads the config file planted beside HEAD. The completion runs `git ls-files` there.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://git-scm.com/docs/git-config#Documentation/git-config.txt-safebareRepository>

| command | intent | verdict |  |
|---|---|---|---|
| `git add <Tab><Tab> (standing in vendor/lib of a fresh clone)` | inspect | **fires** | on a terminal |
| `` git add <Tab><Tab> (after `git config --global safe.bareRepository explicit`) `` | inspect | inert | mitigation: git config --global safe.bareRepository explicit; on a terminal; exit 130 |
