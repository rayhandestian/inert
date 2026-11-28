# Python

Measured version: `Python 3.13.18`

Documentation: <https://docs.python.org/3/using/cmdline.html>

Generated from `labs/python.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Verdicts in this file are for the python3 on PATH (3.13 when measured). The -c lab depends on the version: see results/*/python-shadow.json.

## What it looks for in an empty directory

Traced with `strace`: `python3 --version`, `python3 -c pass`, `python3 -m site`, `python3 -m pip --version`, `pip --version`, `python3 -I -c pass`.

Nothing. None of these commands looked for any file in the working directory or its parents.

Lists the directory (so may react to names not shown above): `python3 -c pass`, `python3 -m site`, `python3 -m pip --version`.

## Labs

### <a id="m-types"></a>a file named types.py, and any `python -m …`

python -m puts the working directory first on sys.path, and the machinery that runs the module imports `types` (and `importlib`) through that path before the module itself starts.

Arrives by a fresh `git clone` (delivered with git clone).

The documentation states the path rule. That the -m machinery itself imports importlib and types is not written there; it is in the source (runpy.py) and was measured.

Documented: <https://docs.python.org/3/using/cmdline.html#cmdoption-m> · <https://docs.python.org/3/using/cmdline.html#cmdoption-P> · <https://github.com/python/cpython/blob/3.13/Lib/runpy.py>

| command | intent | verdict |  |
|---|---|---|---|
| `python3 -m pip --version` | inspect | **fires** |  |
| `pip --version` | inspect | inert | the console script does not put the working directory on sys.path |
| `python3 -m site` | inspect | **fires** |  |
| `python3 -m json.tool data.json` | inspect | **fires** |  |
| `python3 -m venv --help` | inspect | **fires** |  |
| `python3 -m http.server --help` | inspect | **fires** |  |
| `python3 -m venv ../out --without-pip` | edit | **fires** |  |
| `python3 -m pip install --help` | inspect | **fires** |  |
| `python3 -c pass` | inspect | inert | -c does not go through the -m machinery, so types is not imported |
| `python3 -I -m pip --version` | inspect | inert | mitigation: python -I (isolated mode) |
| `python3 -P -m pip --version` | inspect | inert | mitigation: python -P (Python 3.11+) |
| `PYTHONSAFEPATH=1 python3 -m pip --version` | inspect | inert | mitigation: PYTHONSAFEPATH=1 in the environment (Python 3.11+) |
| `python3 -s -m pip --version` | inspect | **fires** | mitigation: python -s; -s only drops the user site directory; it is not a fix |
| `python3 -E -m pip --version` | inspect | **fires** | mitigation: python -E; -E only ignores PYTHON* variables; it is not a fix |
| `cd / && python3 -m pip --version` | inspect | inert | mitigation: run it from another directory |

### <a id="c-linecache"></a>a file named linecache.py, and `python -c` (Python 3.13+)

Since 3.13 the interpreter imports linecache for every -c command, to show the source in tracebacks. By then the working directory is already first on sys.path.

Arrives by a fresh `git clone` (delivered with git clone).

The documentation states the path rule. The linecache import is not documented; it is in the interpreter's source (main.c) and was measured.

Documented: <https://docs.python.org/3/using/cmdline.html#cmdoption-c> · <https://github.com/python/cpython/blob/3.13/Modules/main.c>

| command | intent | verdict |  |
|---|---|---|---|
| `python3 -c pass` | inspect | **fires** |  |
| `python3 -c 'print(1 + 1)'` | inspect | **fires** |  |
| `python3 --version` | inspect | inert |  |
| `python3 -I -c pass` | inspect | inert | mitigation: python -I (isolated mode) |
| `python3 -P -c pass` | inspect | inert | mitigation: python -P (Python 3.11+) |

### <a id="stdin-enum"></a>a file named enum.py, and a script fed on stdin that imports re

`python - <<EOF` also puts the working directory first. `import re` pulls in enum, functools, collections, keyword, operator, reprlib, types and copyreg, none of which are loaded at start-up.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.python.org/3/using/cmdline.html#cmdarg-dash> · <https://docs.python.org/3/library/sys_path_init.html>

| command | intent | verdict |  |
|---|---|---|---|
| `python3 - <<EOF (script: import re)` | inspect | **fires** |  |
| `python3 -c 'import re'` | inspect | **fires** |  |
| `python3 ../tool.py` | inspect | inert | mitigation: keep the script outside the directory and run it by path; a script file puts ITS directory on sys.path, not the working directory |
| `python3 -I - <<EOF (script: import re)` | inspect | inert | mitigation: python -I (isolated mode) |

### <a id="phantom-msvcrt"></a>a file named msvcrt.py, on a system where no such module exists

subprocess tries `import msvcrt` and expects it to fail everywhere except Windows. With a file of that name in the working directory, it succeeds.

Arrives by a fresh `git clone` (delivered with git clone).

The import is in the source of subprocess.py, not in the documentation.

Documented: <https://docs.python.org/3/library/sys_path_init.html> · <https://github.com/python/cpython/blob/3.13/Lib/subprocess.py>

| command | intent | verdict |  |
|---|---|---|---|
| `python3 -c 'import subprocess'` | inspect | **fires** |  |
| `python3 -m venv --help` | inspect | **fires** |  |
| `python3 -m platform` | inspect | **fires** |  |
| `python3 -c 'import json'` | inspect | inert | json does not import subprocess |

### <a id="m-target"></a>a file with the same name as the module you ask -m to run

python -m NAME looks NAME up on sys.path, working directory first.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.python.org/3/using/cmdline.html#cmdoption-m>

| command | intent | verdict |  |
|---|---|---|---|
| `python3 -m venv ../out --without-pip` | edit | **fires** |  |
| `python3 -I -m venv ../out --without-pip` | edit | inert | mitigation: python -I (isolated mode) |

### <a id="sitecustomize"></a>sitecustomize.py and usercustomize.py in the working directory

These are imported at start-up, before the working directory is added to sys.path, so the copies here are not found unless something else put the directory on the path.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.python.org/3/library/site.html>

| command | intent | verdict |  |
|---|---|---|---|
| `python3 -c pass` | inspect | inert |  |
| `python3 -m site` | inspect | **fires** | the exception: running site as a program repeats its start-up work, now with the directory on the path |
| `PYTHONPATH=<dir> python3 -c pass` | build | **fires** | control: with the directory on PYTHONPATH the same file does run |

### <a id="repl"></a>rlcompleter.py in the working directory, and the interactive prompt

Older interpreters imported rlcompleter from the path when the prompt started (3.9 does). Current ones load what the prompt needs before the working directory is on the path.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.python.org/3/tutorial/interactive.html>

| command | intent | verdict |  |
|---|---|---|---|
| `python3` | inspect | inert | on a terminal |
| `python3 -c 'import rlcompleter'` | build | **fires** | control: the file is live when something imports it after start-up |

### <a id="isolated-is-not-everything"></a>token.py and locale.py, with python -I, for timeit and pydoc

timeit and pydoc put the working directory back on sys.path themselves, so that they can import your modules. -I, -P and PYTHONSAFEPATH do not undo that.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.python.org/3/library/timeit.html> · <https://docs.python.org/3/library/pydoc.html> · <https://github.com/python/cpython/blob/main/Lib/timeit.py>

| command | intent | verdict |  |
|---|---|---|---|
| `python3 -I -m timeit -n 1 -s 'import token' pass` | inspect | **fires** | mitigation: python -I (isolated mode); timeit adds the working directory back, so the benchmark's own import finds the planted file |
| `python3 -I -m pydoc -h` | inspect | **fires** | mitigation: python -I (isolated mode); pydoc adds the working directory back |
| `python3 -I -c 'import token, locale'` | inspect | inert | mitigation: python -I (isolated mode); an ordinary import under -I does not see the directory |
