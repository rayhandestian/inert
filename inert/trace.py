"""Run a command under strace and work out which paths it looked for.

Two halves:

* ``parse_trace`` turns ``strace -f -y`` text into ``Event`` objects with
  absolute paths (strace prints paths exactly as the program passed them, so
  relative ones have to be resolved against the right directory).
* ``summarize`` sorts those events into "inside the working directory",
  "in an ancestor of it" (and how many levels up), and "in HOME".

Nothing here touches the traced program's files; it only reads the trace.
"""
from __future__ import annotations

import os
import posixpath
import re
import subprocess
from dataclasses import dataclass
from typing import Iterable, Optional

# Syscalls we ask strace for. %file is "everything that takes a filename".
STRACE_FILTER = "trace=%file,clone,clone3,fork,vfork,fchdir,getdents,getdents64"

_FORKS = {"clone", "clone3", "fork", "vfork"}
_LISTS = {"getdents", "getdents64"}
_NO_PATH = {"getcwd"} | _FORKS
# Syscalls where every string argument is a path. Everywhere else only the
# first string is (readlink's second string is the answer, not a question).
_ALL_STRINGS = {"rename", "renameat", "renameat2", "link", "linkat", "pivot_root"}
# symlink(target, linkpath): the target is link *content*, never looked up.
_LAST_STRING = {"symlink", "symlinkat"}

_UNFINISHED = "<unfinished ...>"
_RESUMED = re.compile(r"^<\.\.\. (\w+) resumed>\s?(.*)$", re.S)
_CLOSE = re.compile(r"\)\s+=\s")
_PID = re.compile(r"^(\d+)\s+(.*)$", re.S)
_FORK_RET = re.compile(r"^(\d+)\s+(?:<\.\.\. )?(?:clone3?|v?fork)\b.*\)\s+=\s+(\d+)\s*$", re.M)
_FD = re.compile(r"^(AT_FDCWD|\d+)<(.*)>$", re.S)
_STR = re.compile(r'^"((?:[^"\\]|\\.)*)"(\.\.\.)?$', re.S)
_STR_ANY = re.compile(r'"((?:[^"\\]|\\.)*)"')
_RET = re.compile(r"^\s*(-?\d+|0x[0-9a-f]+|\?)(?:<[^>]*>)?(?:\s+(E[A-Z0-9]+))?")
_ESC = re.compile(rb"\\([0-7]{1,3}|x[0-9a-fA-F]{2}|.)", re.S)
_SIMPLE_ESC = {b"n": b"\n", b"t": b"\t", b"r": b"\r", b"v": b"\v", b"f": b"\f",
               b"a": b"\a", b"b": b"\b", b"e": b"\x1b"}


@dataclass
class Event:
    """One filename lookup (or directory listing, or exec) made by a process."""
    pid: int
    syscall: str
    path: str
    ok: bool
    errno: Optional[str] = None
    argv: Optional[list] = None
    truncated: bool = False


def _unescape(lit: str) -> str:
    raw = lit.encode("utf-8", "surrogateescape")

    def sub(m):
        g = m.group(1)
        if g[:1] in b"01234567":
            return bytes([int(g, 8) & 0xFF])
        if g[:1] == b"x" and len(g) == 3:
            return bytes([int(g[1:], 16)])
        return _SIMPLE_ESC.get(g, g)

    return _ESC.sub(sub, raw).decode("utf-8", "surrogateescape")


def _split_args(s: str) -> list:
    """Split a syscall argument list on top-level commas."""
    out, depth, start, i, n = [], 0, 0, 0, len(s)
    while i < n:
        c = s[i]
        if c == '"':
            i += 1
            while i < n and s[i] != '"':
                i += 2 if s[i] == "\\" else 1
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "<" and i > 0 and (s[i - 1].isalnum() or s[i - 1] == "_"):
            # fd annotation: 3</some/path>. Paths may contain commas.
            j = s.find(">", i)
            if j != -1:
                i = j
        elif c == "," and depth == 0:
            out.append(s[start:i].strip())
            start = i + 1
        i += 1
    tail = s[start:].strip()
    if tail:
        out.append(tail)
    return out


def _norm(base: str, path: str) -> str:
    p = posixpath.normpath(posixpath.join(base, path))
    return "/" + p.lstrip("/") if p.startswith("//") else p


def parse_trace(text: str, start_cwd: str) -> list:
    """Parse ``strace -f -y`` output into a list of ``Event``."""
    cwd: dict = {}        # pid -> current directory as far as we know
    explicit: set = set() # pids whose cwd we learned from their own calls
    pending: dict = {}    # pid -> text of an unfinished call
    events: list = []

    # A child's first calls can be logged before the parent's fork is logged as
    # finished. Find every parent first, so such a child can inherit in time.
    parent: dict = {}
    for m in _FORK_RET.finditer(text):
        parent[int(m.group(2))] = int(m.group(1))

    def current(pid):
        if pid not in cwd and pid in parent:
            cwd[pid] = current(parent[pid])
        return cwd.get(pid, start_cwd)

    for line in text.splitlines():
        m = _PID.match(line)
        pid, rest = (int(m.group(1)), m.group(2)) if m else (0, line)
        rest = rest.strip()
        if not rest or rest.startswith("---") or rest.startswith("+++"):
            continue
        if rest.endswith(_UNFINISHED):
            pending[pid] = rest[: -len(_UNFINISHED)].rstrip()
            continue
        r = _RESUMED.match(rest)
        if r:
            rest = pending.pop(pid, r.group(1) + "(") + r.group(2)

        lp = rest.find("(")
        close = None
        for close in _CLOSE.finditer(rest):
            pass                      # keep the last ") = "
        if lp <= 0 or close is None or close.start() < lp:
            continue
        name, args, ret = rest[:lp], rest[lp + 1:close.start()], rest[close.end():]
        rm = _RET.match(ret)
        if not rm or rm.group(1) == "?":
            continue
        val, errno = rm.group(1), rm.group(2)
        ok = not val.startswith("-")

        if name in _FORKS:
            if ok and not val.startswith("0x") and int(val) > 0:
                child = int(val)
                if child not in explicit and child not in cwd:
                    cwd[child] = current(pid)
            continue

        tokens = _split_args(args)
        base = current(pid)
        cands = []           # (decoded string, directory to resolve against, truncated)
        prev_fd = None
        first_fd = None
        for tok in tokens:
            f = _FD.match(tok)
            if f:
                prev_fd = f.group(2)
                if first_fd is None:
                    first_fd = prev_fd
                if f.group(1) == "AT_FDCWD":
                    cwd[pid] = base = prev_fd
                    explicit.add(pid)
                continue
            sm = _STR.match(tok)
            if sm:
                cands.append((_unescape(sm.group(1)), prev_fd or base, bool(sm.group(2))))
            prev_fd = None

        if name in _LISTS:
            if first_fd is not None:
                events.append(Event(pid, name, _norm("/", first_fd), ok, errno))
            continue
        if name == "fchdir":
            if ok and first_fd is not None:
                cwd[pid] = _norm("/", first_fd)
                explicit.add(pid)
            continue
        if name in _NO_PATH or not cands:
            continue

        if name in _LAST_STRING:
            cands = cands[-1:]
        elif name not in _ALL_STRINGS:
            cands = cands[:1]

        argv = None
        if name in ("execve", "execveat"):
            lst = next((t for t in tokens if t.startswith("[")), None)
            if lst is not None:
                argv = [_unescape(s) for s in _STR_ANY.findall(lst)]

        for s, b, trunc in cands:
            path = _norm(b, s)
            events.append(Event(pid, name, path, ok, errno, argv, trunc))
            if name == "chdir" and ok:
                cwd[pid] = path
                explicit.add(pid)

    return events


def _bucket(d: dict, rel: str, e: Event) -> None:
    b = d.setdefault(rel, {"found": False, "calls": []})
    if e.ok:
        b["found"] = True
    if e.syscall not in b["calls"]:
        b["calls"].append(e.syscall)


def summarize(events: Iterable, cwd: str, stage_root: str, home: Optional[str] = None) -> dict:
    """Sort events by where they looked relative to ``cwd``.

    ``up`` maps a name to the ancestor levels it was looked for at (1 = the
    parent of cwd). Inside ``stage_root`` every lookup counts, because the
    stage is empty by construction. Above it (``/tmp``, ``/``) a lookup only
    counts if the same name was also looked for lower down; otherwise every
    library load under ``/usr`` would read as "walks up to the root".
    """
    cwd = _norm("/", cwd)
    stage_root = _norm("/", stage_root)
    home = _norm("/", home) if home else None

    ancestors = []
    p = cwd
    while p != "/":
        p = posixpath.dirname(p)
        ancestors.append(p)
    level_of = {a: i + 1 for i, a in enumerate(ancestors)}
    home_is_ancestor = home in level_of if home else False

    out = {"cwd": {}, "up": {}, "home": {}, "lists_cwd": False, "lists_up": [], "reaches_root": [],
           "exec_in_tree": [], "home_level": level_of.get(home) if home else None, "levels": len(ancestors)}
    listed_up: set = set()
    above = []   # (rel, level, inside_stage, event)

    def under(path, d):
        return path.startswith(d.rstrip("/") + "/")

    for e in events:
        path = e.path
        if path == cwd:
            if e.syscall in _LISTS:
                out["lists_cwd"] = True
            continue
        if under(path, cwd):
            rel = path[len(cwd) + 1:]
            if e.syscall in _LISTS:
                continue
            _bucket(out["cwd"], rel, e)
            if e.syscall in ("execve", "execveat"):
                out["exec_in_tree"].append({"path": rel, "level": 0, "ok": e.ok})
            continue
        if path in level_of and e.syscall in _LISTS:
            listed_up.add(level_of[path])
        if path in level_of or e.syscall in _LISTS:
            continue
        if home and not home_is_ancestor and (path == home or under(path, home)):
            if path != home:
                _bucket(out["home"], path[len(home) + 1:], e)
            continue
        for a in ancestors:
            if under(path, a):
                rel = path[len(a.rstrip("/")) + 1:]
                inside = a == stage_root or under(a, stage_root)
                above.append((rel, level_of[a], inside, e))
                break

    low_names = set(out["cwd"]) | {rel for rel, _, inside, _ in above if inside}
    up: dict = {}
    for rel, level, inside, e in above:
        if inside or rel in low_names:
            up.setdefault(rel, set()).add(level)
            if e.syscall in ("execve", "execveat"):
                out["exec_in_tree"].append({"path": rel, "level": level, "ok": e.ok})
    out["up"] = {k: sorted(v) for k, v in sorted(up.items())}
    out["lists_up"] = sorted(listed_up)
    top = len(ancestors)
    out["reaches_root"] = sorted(k for k, v in out["up"].items() if top in v)
    out["cwd"] = dict(sorted(out["cwd"].items()))
    out["home"] = dict(sorted(out["home"].items()))
    return out


def have_strace() -> bool:
    from shutil import which
    return which("strace") is not None


def run_traced(argv: list, cwd: str, env: dict, trace_file: str, timeout: float = 60,
               stdin: Optional[bytes] = None, wrap=lambda cmd: cmd) -> dict:
    """Run ``argv`` under strace. Returns exit status, output and parsed events.

    ``wrap`` may put the whole strace invocation inside a sandbox; strace then
    starts inside it, so the trace holds only the command's own lookups.
    """
    cmd = wrap(["strace", "-f", "-qq", "-y", "-s", "4096", "-e", STRACE_FILTER, "-o", trace_file, "--"] + list(argv))
    timed_out = False
    try:
        proc = subprocess.run(cmd, cwd=cwd, env=env, input=stdin if stdin is not None else b"",
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
        code, out, err = proc.returncode, proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as t:
        timed_out, code, out, err = True, None, t.stdout or b"", t.stderr or b""
    text = ""
    if os.path.exists(trace_file):
        with open(trace_file, "r", encoding="utf-8", errors="surrogateescape") as fh:
            text = fh.read()
    return {"exit": code, "timed_out": timed_out,
            "stdout": out.decode("utf-8", "replace"), "stderr": err.decode("utf-8", "replace"),
            "events": parse_trace(text, start_cwd=cwd)}
