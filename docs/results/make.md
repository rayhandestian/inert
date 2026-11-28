# GNU Make

Measured version: `GNU Make 4.3`

Documentation: <https://www.gnu.org/software/make/manual/make.html>

Generated from `labs/make.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

GNU Make 4.3 from the Ubuntu 24.04 package (/usr/bin/make).

## What it looks for in an empty directory

Traced with `strace`: `make --version`, `make -n`, `make -q`.

| name | also searched in | by |
|---|---|---|
| `GNUmakefile` | this directory only | `make -n`, `make -q` |
| `Makefile` | this directory only | `make -n`, `make -q` |
| `RCS` | this directory only | `make -n`, `make -q` |
| `SCCS` | this directory only | `make -n`, `make -q` |
| `makefile` | this directory only | `make -n`, `make -q` |

Lists the directory (so may react to names not shown above): `make -n`, `make -q`.

## Labs

### <a id="shell-function"></a>a Makefile with a $(shell …) in a variable assignment

`:=` assignments and $(shell …) are evaluated while Make reads the Makefile. -n only stops recipes from running.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://www.gnu.org/software/make/manual/html_node/Reading-Makefiles.html> · <https://www.gnu.org/software/make/manual/html_node/Shell-Function.html> · <https://www.gnu.org/software/make/manual/html_node/Instead-of-Execution.html>

| command | intent | verdict |  |
|---|---|---|---|
| `make --version` | inspect | inert |  |
| `make -n` | inspect | **fires** | "print the commands, don't run them" |
| `make --dry-run all` | inspect | **fires** |  |
| `make -q` | inspect | **fires** | "is anything out of date?" |
| `make -pn` | inspect | **fires** | how scripts and completions list targets |
| `make` | build | **fires** |  |

### <a id="plus-recipe"></a>a Makefile recipe line that starts with +

Recipe lines marked with + (or that mention $(MAKE)) are run even under -n, -q and -t, so that recursive makes can be previewed.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://www.gnu.org/software/make/manual/html_node/Instead-of-Execution.html>

| command | intent | verdict |  |
|---|---|---|---|
| `make -n` | inspect | **fires** |  |
| `make -q` | inspect | **fires** |  |
| `make -pn` | inspect | **fires** |  |
| `make --version` | inspect | inert |  |

### <a id="makefile-in-parent"></a>a Makefile in the parent directory

Make reads GNUmakefile, makefile or Makefile from the working directory only. It does not search upward.

Arrives by a parent directory (delivered with in place).

Documented: <https://www.gnu.org/software/make/manual/html_node/Makefile-Names.html>

| command | intent | verdict |  |
|---|---|---|---|
| `make -n` | inspect | inert | printed the recorded message; exit 2 |
| `cd .. && make -n` | inspect | **fires** | control: the same file fires where it is |
