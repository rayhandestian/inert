# ls, cat, find, grep and friends

Measured version: `ls (GNU coreutils) 9.4`

Documentation: <https://www.gnu.org/software/coreutils/manual/coreutils.html>

Generated from `labs/coreutils.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

GNU coreutils, findutils, grep, file and tar from Ubuntu. No labs: there is no documented way for a directory to make these run something. Your own environment can (LESSOPEN for less, GREP_OPTIONS in old greps, aliases); that is not the directory's doing.

## What it looks for in an empty directory

Traced with `strace`: `ls -la`, `cat README 2>/dev/null; true`, `find . -maxdepth 2`, `grep -rn pattern . ; true`, `head -5 README 2>/dev/null; wc -l README 2>/dev/null; stat . >/dev/null; true`, `file README; true`, `tar -tf archive.tar 2>/dev/null; true`.

| name | also searched in | by |
|---|---|---|
| `README` | this directory only | `cat README 2>/dev/null; true`, `head -5 README 2>/dev/null; wc -l README 2>/dev/null; stat . >/dev/null; true`, `file README; true` |
| `archive.tar` | this directory only | `tar -tf archive.tar 2>/dev/null; true` |

Lists the directory (so may react to names not shown above): `ls -la`, `find . -maxdepth 2`, `grep -rn pattern . ; true`.

## Labs
