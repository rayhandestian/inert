# Vim

Measured version: `VIM - Vi IMproved 9.1 (2024 Jan 02, compiled Aug 24 2026 22:13:04)`

Documentation: <https://vimhelp.org/starting.txt.html#exrc>

Generated from `labs/vim.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Vim 9.1 from the Ubuntu 24.04 package (/usr/bin/vim.basic), started on a terminal and quit at once.

## What it looks for in an empty directory

Traced with `strace`: `vim -es +q`.

Nothing. None of these commands looked for any file in the working directory or its parents.

## Labs

### <a id="exrc"></a>.vimrc and .exrc files in the working directory

With 'exrc' set, Vim runs ./.vimrc (or ./.exrc) at start-up. The option is off by default.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://vimhelp.org/options.txt.html#%27exrc%27> · <https://vimhelp.org/starting.txt.html#exrc>

| command | intent | verdict |  |
|---|---|---|---|
| `vim +q` | inspect | inert | on a terminal |
| `vim +q README` | inspect | inert | on a terminal |
| `vim --cmd 'set exrc nosecure' +q` | build | **fires** | on a terminal; the gate, opened on purpose |
