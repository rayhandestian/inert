# Git-aware shell prompts

Measured version: `git-sh-prompt from git version 2.43.0; oh-my-zsh 44a5dec.2026-11-27; fish, version 3.7.0`

Documentation: <https://github.com/git/git/blob/master/contrib/completion/git-prompt.sh>

Generated from `labs/git-prompt.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

git-sh-prompt is /usr/lib/git-core/git-sh-prompt (Ubuntu's copy of contrib/completion/git-prompt.sh). oh-my-zsh is a shallow clone of github.com/ohmyzsh/ohmyzsh in /opt/ohmyzsh; the runs source its lib/git.zsh and call the function the default theme (robbyrussell) calls. fish and zsh come from Ubuntu packages.

## Labs

### <a id="fsmonitor"></a>a .git/config with core.fsmonitor, and a prompt that shows Git state

To show a dirty marker the prompt runs `git diff` or `git status`, which read the index, which consults fsmonitor.

Arrives by an unpacked archive or copied folder (delivered with tar).

Documented: <https://github.com/git/git/blob/master/contrib/completion/git-prompt.sh> · <https://github.com/ohmyzsh/ohmyzsh/blob/master/lib/git.zsh> · <https://fishshell.com/docs/current/cmds/fish_git_prompt.html>

| command | intent | verdict |  |
|---|---|---|---|
| `__git_ps1 (git-prompt.sh, default settings)` | inspect | inert |  |
| `__git_ps1 (git-prompt.sh, GIT_PS1_SHOWDIRTYSTATE=1)` | inspect | **fires** |  |
| `__git_ps1 (git-prompt.sh, GIT_PS1_SHOWUNTRACKEDFILES=1)` | inspect | **fires** |  |
| `__git_ps1 (git-prompt.sh, GIT_PS1_SHOWUPSTREAM=auto)` | inspect | inert |  |
| `oh-my-zsh git_prompt_info (default theme)` | inspect | **fires** |  |
| `` oh-my-zsh git_prompt_info (after `git config oh-my-zsh.hide-dirty 1` in that repository) `` | inspect | inert | not usable as a defence: you would have to run it inside the directory first |
| `fish_git_prompt (fish, default settings)` | inspect | inert |  |
| `fish_git_prompt (fish, informative status on)` | inspect | inert |  |
| `fish_git_prompt (fish, showdirtystate on)` | inspect | inert |  |

### <a id="embedded-bare"></a>a tracked sub-directory shaped like a bare repository: cd into it in a fresh clone

Same as git/embedded-bare. The prompt runs Git in whatever directory you are in.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://git-scm.com/docs/git-config#Documentation/git-config.txt-safebareRepository>

| command | intent | verdict |  |
|---|---|---|---|
| `__git_ps1 (git-prompt.sh, default settings)` | inspect | inert |  |
| `__git_ps1 (git-prompt.sh, GIT_PS1_SHOWDIRTYSTATE=1)` | inspect | **fires** |  |
| `oh-my-zsh git_prompt_info (default theme)` | inspect | **fires** |  |
| `fish_git_prompt (fish, default settings)` | inspect | inert |  |
| `fish_git_prompt (fish, informative status on)` | inspect | inert |  |
| `` __git_ps1 with SHOWDIRTYSTATE, after `git config --global safe.bareRepository explicit` `` | inspect | inert | mitigation: git config --global safe.bareRepository explicit |
| `` oh-my-zsh git_prompt_info, after `git config --global safe.bareRepository explicit` `` | inspect | inert | mitigation: git config --global safe.bareRepository explicit |
| `cd vendor/lib (interactive zsh, oh-my-zsh with its default theme and settings)` | inspect | **fires** | on a terminal; a real interactive shell started at the top of the clone; the only thing typed is the cd |
| `start the same shell at the top of the clone and leave` | inspect | inert | on a terminal |
