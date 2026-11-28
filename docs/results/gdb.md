# GDB

Measured version: `GNU gdb (Ubuntu 15.1-1ubuntu1~24.04.1) 15.1`

Documentation: <https://sourceware.org/gdb/current/onlinedocs/gdb.html/Auto_002dloading-safe-path.html>

Generated from `labs/gdb.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

GDB from the Ubuntu 24.04 package (/usr/bin/gdb).

## What it looks for in an empty directory

Traced with `strace`: `gdb -batch`.

| name | also searched in | by |
|---|---|---|
| `.gdbinit` | the home directory as well (not the directories between) | `gdb -batch` |

## Labs

### <a id="gdbinit"></a>a .gdbinit file

GDB would run the commands in ./.gdbinit at start-up, but only if the file is inside its auto-load safe path. By default it is not, and GDB says so.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://sourceware.org/gdb/current/onlinedocs/gdb.html/Auto_002dloading-safe-path.html> · <https://sourceware.org/gdb/current/onlinedocs/gdb.html/Initialization-Files.html>

| command | intent | verdict |  |
|---|---|---|---|
| `gdb -batch` | inspect | inert | printed the recorded message |
| `gdb -iex 'set auto-load safe-path /' -batch` | build | **fires** | the gate, opened on purpose |
