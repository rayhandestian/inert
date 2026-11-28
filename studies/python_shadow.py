#!/usr/bin/env python3
"""Which module names can the working directory shadow, for which command?

For `python -m …`, `python -c …`, a script on stdin and the bare REPL, Python
puts the working directory first on sys.path. Any module the command imports
after start-up that is not built in, frozen or already loaded is then looked
for in the working directory before the standard library.

This study measures that directly. It fills a directory with one small file
per importable top-level name. Each file, when imported, appends its own name
to a log, then loads the real module in its place so the program carries on.
The log is the list of names the directory could have shadowed.

Usage:  python3 -I studies/python_shadow.py [--python /path/to/python] --out FILE.json
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from inert.labs import _run_plain, _run_pty   # noqa: E402
from inert.stage import keep_var              # noqa: E402

# The shim uses only modules that are always in sys.modules, so it cannot
# itself trigger a lookup in the working directory.
SHIM = '''\
# inert shim for {name!r}: log the import, then become the real module.
import sys as _s
try:
    _f = open({log!r}, "a"); _f.write(__name__ + "\\n"); _f.close()
except OSError:
    pass
_fi = _s.modules["_frozen_importlib"]
_fe = _s.modules["_frozen_importlib_external"]
_spec = _fe.PathFinder.find_spec(__name__, [p for p in _s.path if p not in ("", ".", {cwd!r})])
if _spec is None:
    # No such module on this platform (msvcrt on Linux, say). The program
    # expects the import to fail, so fail the same way, but note the name:
    # a file with this name in the directory would have been imported.
    try:
        _f = open({log!r}, "a"); _f.write(__name__ + " phantom\\n"); _f.close()
    except OSError:
        pass
    raise ModuleNotFoundError("No module named %r" % __name__, name=__name__)
_m = _fi.module_from_spec(_spec)
_s.modules[__name__] = _m
_spec.loader.exec_module(_m)
'''

# label, argv after the interpreter, mode ("plain" | "pty" | "stdin"), input text
COMMANDS = [
    ("python -c pass", ["-c", "pass"], "plain", None),
    ("python -c 'import json'", ["-c", "import json"], "plain", None),
    ("python -c 'import re, json, subprocess, pathlib'", ["-c", "import re, json, subprocess, pathlib"], "plain", None),
    ("python - <<EOF (script on stdin: import json, re)", ["-"], "stdin", "import json, re\n"),
    ("python  (interactive, then exit)", [], "pty", "exit()\n"),
    ("python -m pip --version", ["-m", "pip", "--version"], "plain", None),
    ("python -m pip list", ["-m", "pip", "list"], "plain", None),
    ("python -m venv --help", ["-m", "venv", "--help"], "plain", None),
    ("python -m venv ../out --without-pip", ["-m", "venv", "../out", "--without-pip"], "plain", None),
    ("python -m json.tool data.json", ["-m", "json.tool", "data.json"], "plain", None),
    ("python -m http.server --help", ["-m", "http.server", "--help"], "plain", None),
    ("python -m pytest --version", ["-m", "pytest", "--version"], "plain", None),
    ("python -m unittest --help", ["-m", "unittest", "--help"], "plain", None),
    ("python -m timeit -n 1 pass", ["-m", "timeit", "-n", "1", "pass"], "plain", None),
    ("python -m pydoc -h", ["-m", "pydoc", "-h"], "plain", None),
    ("python -m site", ["-m", "site"], "plain", None),
    ("python -m sysconfig", ["-m", "sysconfig"], "plain", None),
    ("python -m platform", ["-m", "platform"], "plain", None),
    ("python -m calendar", ["-m", "calendar"], "plain", None),
    ("python -m base64 -h", ["-m", "base64", "-h"], "plain", None),
    ("python -m zipfile -l a.zip", ["-m", "zipfile", "-l", "a.zip"], "plain", None),
    ("python -m tarfile -l a.tar", ["-m", "tarfile", "-l", "a.tar"], "plain", None),
    ("python -m compileall -h", ["-m", "compileall", "-h"], "plain", None),
    ("python -m pdb -h", ["-m", "pdb", "-h"], "plain", None),
    ("python -m ensurepip --version", ["-m", "ensurepip", "--version"], "plain", None),
    ("python -m this", ["-m", "this"], "plain", None),
]

# label, extra interpreter flags, extra environment
GUARDS = [
    ("(none)", [], {}),
    ("-I", ["-I"], {}),
    ("-P", ["-P"], {}),
    ("PYTHONSAFEPATH=1", [], {"PYTHONSAFEPATH": "1"}),
    ("-s", ["-s"], {}),
    ("-E", ["-E"], {}),
]


def candidates(python):
    """Every top-level name the interpreter could import, asked in isolated mode."""
    code = ("import json, pkgutil, sys;"
            "names = set(getattr(sys, 'stdlib_module_names', ())) | {m.name for m in pkgutil.iter_modules()};"
            "print(json.dumps(sorted(n for n in names if n.isidentifier() and n != '__main__')))")
    out = subprocess.run([python, "-I", "-c", code], stdout=subprocess.PIPE, check=True, cwd="/").stdout
    return json.loads(out)


def version(python):
    return subprocess.run([python, "-I", "-c", "import sys; print(sys.version.split()[0])"],
                          stdout=subprocess.PIPE, cwd="/").stdout.decode().strip()


def measure(python, names, argv, mode, text, flags, extra_env):
    root = os.path.realpath(tempfile.mkdtemp(prefix="inert.shadow."))
    try:
        cwd = os.path.join(root, "w", "cwd")
        home = os.path.join(root, "home")
        log = os.path.join(root, "imports.log")
        os.makedirs(cwd)
        os.makedirs(home)
        # `python -m pip` would run ./pip.py as the program itself. That case is
        # obvious and is covered by a lab; here we want the *other* names, so
        # the -m target gets no shim.
        target = argv[1].split(".")[0] if argv[:1] == ["-m"] else None
        for n in names:
            if n == target:
                continue
            with open(os.path.join(cwd, n + ".py"), "w") as fh:
                fh.write(SHIM.format(name=n, log=log, cwd=cwd))
        # harmless data files for the commands that want one
        with open(os.path.join(cwd, "data.json"), "w") as fh:
            fh.write('{"a": 1}\n')
        shutil.make_archive(os.path.join(root, "a"), "zip", home)
        shutil.make_archive(os.path.join(root, "a"), "tar", home)
        shutil.move(os.path.join(root, "a.zip"), cwd)
        shutil.move(os.path.join(root, "a.tar"), cwd)

        env = {k: v for k, v in os.environ.items() if keep_var(k)}
        env.update(HOME=home, TERM="xterm-256color", PWD=cwd, PYTHONDONTWRITEBYTECODE="1")
        env.update(extra_env)
        cmd = [python] + flags + argv
        if mode == "pty":
            code, out, timed_out = _run_pty(cmd, cwd, env, text, 30)
        else:
            code, out, timed_out = _run_plain(cmd, cwd, env, text if mode == "stdin" else None, 60)
        seen, phantom = [], []
        if os.path.exists(log):
            with open(log) as fh:
                for line in fh:
                    parts = line.split()
                    if not parts:
                        continue
                    if parts[0] not in seen:
                        seen.append(parts[0])
                    if len(parts) > 1 and parts[0] not in phantom:
                        phantom.append(parts[0])
        return {"shadowable": seen, "phantom": phantom, "exit": code, "timed_out": timed_out, "tail": out[-300:].replace(root, "<stage>")}
    finally:
        shutil.rmtree(root, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", help="substring of a command label")
    a = ap.parse_args()

    names = candidates(a.python)
    ver = version(a.python)
    result = {"python": ver, "executable": a.python, "candidate_names": len(names), "commands": []}
    for label, argv, mode, text in COMMANDS:
        if a.only and a.only not in label:
            continue
        row = {"command": label, "guards": {}}
        for glabel, flags, extra in GUARDS:
            if glabel in ("-P", "PYTHONSAFEPATH=1") and tuple(int(x) for x in ver.split(".")[:2]) < (3, 11):
                continue
            row["guards"][glabel] = measure(a.python, names, argv, mode, text, flags, extra)
        base = row["guards"]["(none)"]
        print("%-52s %3d shadowable  | %s" % (
            label, len(base["shadowable"]),
            "  ".join("%s:%d" % (g, len(r["shadowable"])) for g, r in row["guards"].items() if g != "(none)")),
            flush=True)
        result["commands"].append(row)
    with open(a.out, "w") as fh:
        json.dump(result, fh, indent=1)
    print("python %s, %d candidate names, written to %s" % (ver, len(names), a.out))


if __name__ == "__main__":
    main()
