"""Load lab files and run them.

A lab file (TOML, one per tool) holds two kinds of experiment:

``[[probe]]``  run a command in an *empty* directory under strace and record
               every path it looked for there and in the directories above.
``[[lab]]``    plant files, run commands, and see whether the canary fired.

See docs/LABS.md for the format.
"""
from __future__ import annotations

import os
import re
import shlex
import shutil
import signal
import stat
import subprocess
import threading
import time

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    tomllib = None

from . import sandbox
from .stage import LAYOUTS, Stage
from .trace import run_traced, summarize

ARRIVES = ("clone", "archive", "ancestor")
INTENTS = ("inspect", "check", "sync", "edit", "build")
EXPECT = ("fires", "inert")

_TOOL_KEYS = {"id", "name", "version", "requires", "docs", "env", "notes", "writable", "real_home_ok"}
_PROBE_KEYS = {"id", "argv", "sh", "shell", "note", "label", "env", "stdin", "timeout", "requires",
               "empty_home_only"}
_LAB_KEYS = {"id", "title", "arrives", "docs", "why", "setup", "prepare", "files", "cwd", "env", "run",
             "requires", "notes", "paired_with", "empty_home_only"}
_RUN_KEYS = {"id", "argv", "sh", "shell", "label", "intent", "expect", "note", "recipe", "match", "env",
             "stdin", "pty", "timeout", "linger", "requires", "empty_home_only", "requires_root"}
_FILE_KEYS = {"content", "append", "symlink", "mode"}
_ID = re.compile(r"^[a-z0-9][a-z0-9._-]*$")

OUTPUT_TAIL = 1200


class LabError(Exception):
    pass


def _check_keys(where: str, table: dict, allowed: set, required: tuple = ()) -> None:
    for k in table:
        if k not in allowed:
            raise LabError("%s: unknown key %r (allowed: %s)" % (where, k, ", ".join(sorted(allowed))))
    for k in required:
        if k not in table:
            raise LabError("%s: missing required key %r" % (where, k))


def _check_id(where: str, table: dict, seen: set) -> None:
    i = table.get("id")
    if not isinstance(i, str) or not _ID.match(i):
        raise LabError("%s: id must match %s, got %r" % (where, _ID.pattern, i))
    if i in seen:
        raise LabError("%s: duplicate id %r" % (where, i))
    seen.add(i)


def _check_cmd(where: str, t: dict) -> None:
    if ("argv" in t) == ("sh" in t):
        raise LabError("%s: give exactly one of argv (a list) or sh (a shell line)" % where)
    if "argv" in t and not (isinstance(t["argv"], list) and t["argv"] and all(isinstance(a, str) for a in t["argv"])):
        raise LabError("%s: argv must be a non-empty list of strings" % where)
    if t.get("shell", "sh") not in ("sh", "bash", "zsh"):
        raise LabError("%s: shell must be sh, bash or zsh" % where)


def _check_rel(where: str, rel: str) -> None:
    norm = os.path.normpath(rel)
    if os.path.isabs(rel) or norm == ".." or norm.startswith("../"):
        raise LabError("%s: path %r would escape the fixture" % (where, rel))


def load_tool(path: str) -> dict:
    if tomllib is None:
        raise LabError("lab files need Python 3.11+ (tomllib)")
    with open(path, "rb") as fh:
        try:
            doc = tomllib.load(fh)
        except tomllib.TOMLDecodeError as e:
            raise LabError("%s: %s" % (path, e))
    for k in doc:
        if k not in ("tool", "probe", "lab"):
            raise LabError("%s: unknown top-level table %r" % (path, k))
    tool = doc.get("tool")
    if not isinstance(tool, dict):
        raise LabError("%s: missing [tool]" % path)
    _check_keys("%s [tool]" % path, tool, _TOOL_KEYS, ("id", "name", "version"))
    _check_id("%s [tool]" % path, tool, set())

    seen: set = set()
    for p in doc.get("probe", []):
        w = "%s probe %r" % (path, p.get("id"))
        _check_keys(w, p, _PROBE_KEYS, ("id",))
        _check_id(w, p, seen)
        _check_cmd(w, p)

    seen = set()
    for lab in doc.get("lab", []):
        w = "%s lab %r" % (path, lab.get("id"))
        _check_keys(w, lab, _LAB_KEYS, ("id", "title", "arrives", "run"))
        _check_id(w, lab, seen)
        if lab["arrives"] not in ARRIVES:
            raise LabError("%s: arrives must be one of %s" % (w, ", ".join(ARRIVES)))
        if "cwd" in lab:
            _check_rel(w + " cwd", lab["cwd"])
        for rel, spec in lab.get("files", {}).items():
            _check_rel(w + " files", rel)
            if isinstance(spec, dict):
                _check_keys("%s file %r" % (w, rel), spec, _FILE_KEYS)
                if sum(k in spec for k in ("content", "append", "symlink")) != 1:
                    raise LabError("%s file %r: give exactly one of content, append, symlink" % (w, rel))
            elif not isinstance(spec, str):
                raise LabError("%s file %r: must be a string or a table" % (w, rel))
        rseen: set = set()
        for run in lab["run"]:
            rw = "%s run %r" % (w, run.get("id"))
            _check_keys(rw, run, _RUN_KEYS, ("id", "intent"))
            _check_id(rw, run, rseen)
            _check_cmd(rw, run)
            if run["intent"] not in INTENTS:
                raise LabError("%s: intent must be one of %s" % (rw, ", ".join(INTENTS)))
            if "expect" in run and run["expect"] not in EXPECT:
                raise LabError("%s: expect must be one of %s" % (rw, ", ".join(EXPECT)))
            if "match" in run:
                if not (isinstance(run["match"], str) and run["match"].strip()):
                    raise LabError("%s: match must be a non-empty regex: an empty one asserts nothing" % rw)
                try:
                    re.compile(run["match"])
                except re.error as e:
                    raise LabError("%s: match is not a valid regex: %s" % (rw, e))
    doc.setdefault("probe", [])
    doc.setdefault("lab", [])
    ids = {lab["id"] for lab in doc["lab"]}
    for lab in doc["lab"]:
        w = "%s lab %r" % (path, lab["id"])
        if "paired_with" in lab and (lab["paired_with"] not in ids or lab["paired_with"] == lab["id"]):
            raise LabError("%s: paired_with names no other lab in this file: %r" % (w, lab["paired_with"]))
        if "paired_with" in lab:
            sibling = next(l for l in doc["lab"] if l["id"] == lab["paired_with"])
            if all("expect" in r for r in sibling["run"]) and not any(r["expect"] == "fires" for r in sibling["run"]):
                raise LabError("%s: paired_with names lab %r, in which nothing is expected to fire"
                               % (w, lab["paired_with"]))
        # Once every run has a recorded verdict, an all-inert lab must show that
        # its plant is live some other way; otherwise it may just be broken.
        runs = lab["run"]
        if all("expect" in r for r in runs) and not (
                any(r["expect"] == "fires" for r in runs) or any("match" in r for r in runs)
                or "paired_with" in lab):
            raise LabError("%s: no positive control: no run fires, none asserts a message with match, "
                           "and the lab is not paired_with one that does" % w)
    doc["path"] = path
    return doc


# ---------------------------------------------------------------- running

_SHOWN = {"{{HOME}}": "$HOME", "{{REAL_HOME}}": "~", "{{ROOT}}": "<dir>", "{{CWD}}": "<cwd>",
          "{{CANARY}}": "<canary>", "{{MARKER}}": "<marker>"}
_SAFE_ARG = re.compile(r"^[A-Za-z0-9_@%+=:,./<>-]+$")


def display(text: str) -> str:
    """A command as shown in tables: placeholders by name, not by the path of one particular run."""
    for k, v in _SHOWN.items():
        text = text.replace(k, v)
    return text


def _quote(arg: str) -> str:
    """Quote one argument for display the way a person would type it."""
    if arg and _SAFE_ARG.match(arg):
        return arg
    if "'" in arg and not re.search(r'["$`\\!]', arg):
        return '"%s"' % arg
    return shlex.quote(arg)


def _exact(spec: dict) -> str:
    """The command line of a run or probe, as a person would type it."""
    if "sh" in spec:
        return display(spec["sh"])
    return " ".join(_quote(display(a)) for a in spec["argv"])


def shown(spec: dict, lab: dict | None = None) -> str:
    """What a table calls this run or probe.

    A label if the lab file gives one. Otherwise the command line, with the
    variables its lab and the run itself set written in front of it, because
    they are part of what was measured and rows from different labs meet in
    the summary tables. (Variables set for a whole tool are listed once, on
    the tool's page.)
    """
    if spec.get("label"):
        return spec["label"]
    env = dict((lab or {}).get("env") or {}, **(spec.get("env") or {}))
    sets = ["%s=%s" % (k, _quote(display(v)) if v else "") for k, v in env.items()]
    if not sets:
        return _exact(spec)
    if "sh" in spec:
        return "%s   (with %s)" % (_exact(spec), " ".join(sets))
    return " ".join(sets + [_exact(spec)])


# A lab may write to its run's HOME: that HOME is an empty directory made for
# the run. With ``--home real`` it is the user's own, and the same command
# would overwrite their files or change their global configuration. Such
# commands are recognised by what they are written with, and are never run
# against a real home directory.
_USER_STATE = re.compile(
    r"\$HOME\b|\$\{HOME\}|\$\{?XDG_\w+"   # HOME and the XDG directories in a shell line
    r"|(?<![\w/.~])~\w*(?=[/\s\"')]|$)"       # a tilde the shell would expand (~, ~/x, ~name/x)
    r"|\{\{REAL_HOME\}\}"
    r"|(?<!\S)--global\b|(?<!\S)--user\b|(?<!\S)-g(?!\S)"
    r"|\bconfig\s+set\b|\benv\s+-w\b|\bdirenv\s+allow\b")
LOOKING = ("inspect", "check")
NOT_REVIEWED = ("this tool's labs have not been reviewed for use with a real home directory "
                "(real_home_ok in the lab file), so they are only run with an empty HOME")
ON_A_TERMINAL = ("runs on a terminal, where the caller's own pager, editor or line editor would take part "
                 "and write its history, so it is only run with an empty HOME")
NEEDS_EMPTY_HOME = ("writes to the home directory or to user-level configuration, or needs a home "
                    "directory prepared by its lab, so it is only run with an empty HOME")


def _texts(spec: dict):
    if "sh" in spec:
        yield spec["sh"]
    if "argv" in spec:
        yield " ".join(spec["argv"])
    if "stdin" in spec:
        yield spec["stdin"]
    for step in spec.get("setup", []) + spec.get("prepare", []):
        yield " ".join(step)
    for value in (spec.get("env") or {}).values():
        yield value
    # Planted files are data, so a tilde or $HOME in them means nothing here;
    # the harness's own placeholder for the real home does.
    for planted in (spec.get("files") or {}).values():
        for part in ([planted] if isinstance(planted, str) else
                     [planted.get(k, "") for k in ("content", "append", "symlink")]):
            if "{{REAL_HOME}}" in part:
                yield "{{REAL_HOME}}"


def touches_user_state(*specs: dict) -> bool:
    """True if a run or probe (or the lab around it) must never see a real home directory.

    Pass the run and its lab, not the tool: a tool-wide variable such as a
    shared compiler cache is a property of every run and is judged when the
    tool is marked ``real_home_ok``.
    """
    return any(s.get("empty_home_only") or any(_USER_STATE.search(text) for text in _texts(s)) for s in specs)


def _command(spec: dict, stage: Stage, cwd: str, fixture: str) -> list:
    if "argv" in spec:
        return [stage.expand(a, cwd, fixture) for a in spec["argv"]]
    return [spec.get("shell", "sh"), "-c", stage.expand(spec["sh"], cwd, fixture)]


def _missing(tool: dict, *specs: dict) -> str | None:
    """Name of the first required executable that is not on PATH, if any."""
    need = list(tool.get("requires") or [tool["version"][0]])
    specs = tuple(s for s in specs if s is not tool)
    for s in specs:
        need += s.get("requires", [])
        if "argv" in s and not s["argv"][0].startswith(("./", "/", "{{")):
            need.append(s["argv"][0])
        elif "sh" in s:
            need.append(s.get("shell", "sh"))
    for n in need:
        if shutil.which(n) is None:
            return n
    return None


def _merged_env(stage: Stage, cwd: str, real_home: bool, *tables: dict) -> dict:
    extra: dict = {}
    for t in tables:
        extra.update(t.get("env", {}))
    return stage.env(cwd=cwd, extra=extra, real_home=real_home)


def _reap(pid: int) -> None:
    """Kill whatever the command left running in its process group."""
    try:
        os.killpg(pid, signal.SIGKILL)
    except (OSError, ProcessLookupError):
        pass


LINGER = 0.2   # seconds to wait after the command exits before killing what it left behind


def _run_plain(cmd, cwd, env, stdin, timeout, linger=0.0):
    """Run with pipes. Returns (exit code or None, combined output, timed_out).

    The command's exit ends the run even if a child it left behind still holds
    the output pipe open; such children get ``linger`` seconds and are killed.
    """
    try:
        proc = subprocess.Popen(cmd, cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, start_new_session=True)
    except (FileNotFoundError, PermissionError) as e:
        return 127, str(e), False
    chunks = []

    def pump():
        try:
            for chunk in iter(lambda: proc.stdout.read1(65536), b""):
                chunks.append(chunk)
        except (OSError, ValueError):
            pass

    reader = threading.Thread(target=pump, daemon=True)
    reader.start()
    try:
        if stdin:
            proc.stdin.write(stdin.encode())
        proc.stdin.close()
    except OSError:
        pass
    timed_out = False
    try:
        proc.wait(timeout=timeout)
        time.sleep(linger)
    except subprocess.TimeoutExpired:
        timed_out = True
    _reap(proc.pid)
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        pass
    reader.join(timeout=3)
    return (None if timed_out else proc.returncode), b"".join(chunks).decode("utf-8", "replace"), timed_out


def _take_terminal():
    """In the child: make the pseudo-terminal on stdin the controlling terminal."""
    import fcntl
    import termios
    try:
        fcntl.ioctl(0, termios.TIOCSCTTY, 0)
    except OSError:
        pass


def _run_pty(cmd, cwd, env, stdin, timeout, linger=LINGER):
    """Run on a pseudo-terminal and type ``stdin`` into it.

    ``stdin`` is typed one line at a time. Each line is sent only once the
    program has been quiet for a moment, as a person would wait for a prompt.
    A line gets Enter appended unless it ends in a control character: "make \t\t"
    presses Tab twice and waits, "\x03" is a bare Ctrl-C.
    """
    import pty
    import select
    master, slave = pty.openpty()
    try:
        proc = subprocess.Popen(cmd, cwd=cwd, env=env, stdin=slave, stdout=slave, stderr=slave,
                                start_new_session=True, close_fds=True, preexec_fn=_take_terminal)
    except (FileNotFoundError, PermissionError) as e:
        os.close(master)
        os.close(slave)
        return 127, str(e), False
    os.close(slave)
    chunks = [c for c in (stdin or "").split("\n")]
    if chunks and chunks[-1] == "":
        chunks.pop()
    out = b""
    start = last_output = time.time()
    deadline = start + timeout
    timed_out = False
    QUIET, FIRST, PATIENCE = 0.4, 0.5, 6.0
    waiting_since = start
    while True:
        now = time.time()
        if now > deadline:
            timed_out = True
            break
        r, _, _ = select.select([master], [], [], 0.05)
        if r:
            try:
                chunk = os.read(master, 65536)
            except OSError:
                chunk = b""
            if not chunk:
                break
            out += chunk
            last_output = time.time()
            continue
        if proc.poll() is not None:
            break
        now = time.time()
        quiet = now - last_output >= QUIET and now - start >= FIRST
        if chunks and (quiet or now - waiting_since >= PATIENCE):
            text = chunks.pop(0)
            if not text or ord(text[-1]) >= 32:
                text += "\n"
            try:
                os.write(master, text.encode())
            except OSError:
                chunks = []
            last_output = waiting_since = time.time()
    if not timed_out:
        time.sleep(linger)       # the same grace period for leftovers as a run on pipes
    _reap(proc.pid)
    try:
        proc.wait(timeout=3)
    except subprocess.TimeoutExpired:
        pass
    os.close(master)
    return (None if timed_out else proc.returncode), out.decode("utf-8", "replace").replace("\r\n", "\n"), timed_out


def _is_char_device(path: str) -> bool:
    try:
        return stat.S_ISCHR(os.stat(path).st_mode)
    except OSError:
        return False


def _restore_devnull() -> None:
    """A command run as root can replace /dev/null with a file. Put it back."""
    try:
        if os.path.lexists("/dev/null"):
            os.remove("/dev/null")
        os.mknod("/dev/null", 0o666 | stat.S_IFCHR, os.makedev(1, 3))
        os.chmod("/dev/null", 0o666)
    except OSError:
        pass


def _plant(stage: Stage, build: str, cwd: str, files: dict, fixture: str | None = None) -> None:
    """Write the lab's files under ``build``; placeholders point at the final ``fixture``."""
    fixture = fixture or build
    for rel, spec in files.items():
        dest = os.path.join(build, rel)
        os.makedirs(os.path.dirname(dest) or build, exist_ok=True)
        if isinstance(spec, str):
            spec = {"content": spec}
        if "symlink" in spec:
            if os.path.lexists(dest):
                os.remove(dest)
            os.symlink(stage.expand(spec["symlink"], cwd, fixture), dest)
            continue
        text = stage.expand(spec.get("content", spec.get("append", "")), cwd, fixture)
        with open(dest, "a" if "append" in spec else "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        if "mode" in spec:
            os.chmod(dest, int(str(spec["mode"]), 8))


_GIT = ["git", "-c", "user.name=inert", "-c", "user.email=inert@example.invalid", "-c", "commit.gpgsign=false",
        "-c", "core.hooksPath=/dev/null", "-c", "init.defaultBranch=main", "-c", "core.autocrlf=false",
        "-c", "advice.detachedHead=false"]
DELIVERY = {"clone": "git clone", "archive": "tar", "ancestor": "in place"}


def _planted_paths(src: str) -> list:
    out = []
    for base, dirs, files in os.walk(src):
        for f in files:
            out.append(os.path.relpath(os.path.join(base, f), src))
    return sorted(out)


def _deliver(arrives: str, src: str, dest: str, env: dict, box=lambda cmd: cmd) -> str | None:
    """Move the built fixture from ``src`` to ``dest`` the way a victim would receive it.

    Returns an error string if the fixture cannot arrive that way.
    """
    henv = dict(env, GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0")

    def sh(cmd, cwd):
        return _run_plain(box(cmd), cwd, henv, None, 300)

    if arrives == "archive":
        tarball = src + ".tar"
        for cmd, cwd in ((["tar", "-cf", tarball, "."], src), (["tar", "-xf", tarball], dest)):
            code, out, _ = sh(cmd, cwd)
            if code != 0:
                return "tar failed: %s" % out[-300:]
        return None

    # clone: commit everything, clone it, and check every planted file made it across.
    if os.path.lexists(os.path.join(src, ".git")) and not os.path.isdir(os.path.join(src, ".git", "objects")):
        planted = [p for p in _planted_paths(src) if p == ".git" or p.startswith(".git/")]
        return "does not survive a git clone: %s (git never transfers .git/ contents)" % ", ".join(planted)
    wanted = [p for p in _planted_paths(src) if not p.startswith(".git/")]
    if os.path.isdir(os.path.join(src, ".git")):
        return "a lab that arrives by clone must not create .git in setup"
    for cmd in (_GIT + ["init", "-q", "."], _GIT + ["add", "-A", "-f", "."],
                _GIT + ["commit", "-q", "--allow-empty", "-m", "fixture"]):
        code, out, _ = sh(cmd, src)
        if code != 0:
            return "%s failed: %s" % (" ".join(cmd[-3:]), out[-300:])
    code, out, _ = sh(_GIT + ["clone", "-q", src, dest], os.path.dirname(dest))
    if code != 0:
        return "git clone failed: %s" % out[-300:]
    lost = [p for p in wanted if not os.path.lexists(os.path.join(dest, p))]
    if lost:
        return "does not survive a git clone: %s" % ", ".join(lost)
    return None


def _boxer(tool: dict, stage: Stage, real_home: bool = False):
    """Return (wrap, sandboxed): a function that puts a command in the sandbox, if there is one.

    With the real HOME (``inert audit``) the home directory stays writable, as
    it is when you run these tools yourself; the rest of the system does not.
    """
    if not sandbox.active():
        return (lambda cmd: cmd), False
    writable = [os.path.expanduser("~")] if real_home else []
    for w in tool.get("writable", []):
        path = stage.expand(w)
        if os.path.isdir(path):          # a cache that is not there yet is not created on anyone's behalf
            writable.append(path)
    return (lambda cmd: sandbox.wrap(cmd, writable)), True


def _files_under(top: str) -> set:
    found = set()
    for base, dirs, files in os.walk(top):
        rel = os.path.relpath(base, top)
        for name in files:
            found.add(os.path.normpath(os.path.join(rel, name)))
        for name in dirs:
            if os.path.islink(os.path.join(base, name)):
                found.add(os.path.normpath(os.path.join(rel, name)))
    return found


def _summarise_paths(paths: set, depth: int = 3, limit: int = 12) -> list:
    """New files in the run's HOME, cut to ``depth`` components so a cache reads as one line."""
    short = set()
    for p in paths:
        parts = p.split(os.sep)
        short.add("/".join(parts[:depth] + ["…"]) if len(parts) > depth else "/".join(parts))
    short = sorted(short)
    return short[:limit] + (["… and %d more" % (len(short) - limit)] if len(short) > limit else [])


def tool_version(doc: dict) -> str:
    """First line of the tool's version command, run like any other command of the harness:
    in an empty directory, with an empty HOME and the short environment, sandboxed where possible.
    (Several version commands load project files; the labs show which.)"""
    tool = doc["tool"]
    stage = Stage("outside")
    try:
        box, _ = _boxer(tool, stage)
        env = _merged_env(stage, stage.cwd, False, tool)
        code, out, _ = _run_plain(box(list(tool["version"])), stage.cwd, env, None, 60)
        lines = [l for l in out.splitlines() if l.strip()]
        return lines[0].strip() if lines else ""
    except OSError:
        return ""
    finally:
        stage.cleanup()


def run_lab(doc: dict, lab: dict, real_home: bool = False, only: str | None = None,
            keep: bool = False, intents: tuple | None = None) -> dict:
    """Run every command of one lab, each in a freshly built fixture.

    ``intents`` limits the runs to those intents. With ``real_home`` the limit
    is always looking and checking: nothing that installs, builds or edits is
    run against a person's own home directory, and neither is any run that
    would write there itself (see ``touches_user_state``).
    """
    tool = doc["tool"]
    if real_home:
        intents = tuple(i for i in (intents or LOOKING) if i in LOOKING)
    result = {"id": lab["id"], "title": lab["title"], "arrives": lab["arrives"],
              "delivery": DELIVERY[lab["arrives"]], "plants": sorted(lab.get("files", {})), "runs": []}
    for run in lab["run"]:
        if only and run["id"] != only:
            continue
        if intents is not None and run["intent"] not in intents:
            continue
        rr = {"id": run["id"], "intent": run["intent"], "expect": run.get("expect"),
              "command": shown(run, lab)}
        if "label" in run:
            rr["exact"] = _exact(run)
        for k in ("note", "pty"):
            if k in run:
                rr[k] = run[k]
        if "recipe" in run:
            rr["recipe"] = display(run["recipe"])
        miss = _missing(tool, lab, run)
        if miss:
            rr.update(status="skipped", skip_reason="%s not found on PATH" % miss)
            result["runs"].append(rr)
            continue
        if real_home and not tool.get("real_home_ok"):
            rr.update(status="skipped", skip_reason=NOT_REVIEWED, needs_empty_home=True)
            result["runs"].append(rr)
            continue
        if real_home and touches_user_state(run, lab):
            rr.update(status="skipped", skip_reason=NEEDS_EMPTY_HOME, needs_empty_home=True)
            result["runs"].append(rr)
            continue
        if real_home and run.get("pty"):
            rr.update(status="skipped", skip_reason=ON_A_TERMINAL, needs_empty_home=True)
            result["runs"].append(rr)
            continue
        if run.get("requires_root") and os.geteuid() != 0:
            rr.update(status="skipped", skip_reason="needs root")
            result["runs"].append(rr)
            continue

        stage = Stage("outside")
        try:
            fixture = stage.cwd
            cwd = os.path.normpath(os.path.join(fixture, lab.get("cwd", ".")))
            box, boxed = _boxer(tool, stage, real_home)
            result["sandbox"] = boxed
            # The fixture is always built with an empty HOME and the short
            # environment, also when the measured command will see a real one:
            # set-up steps are the lab's own commands, and a person's settings
            # (a signing key, a GIT_DIR, a hook path) are not theirs to use.
            build_box, _ = _boxer(tool, stage, False)
            in_place = lab["arrives"] == "ancestor"
            build = fixture if in_place else os.path.join(stage.root, "src")
            os.makedirs(build, exist_ok=True)
            setup_env = dict(_merged_env(stage, build, False, tool, lab), GIT_CONFIG_NOSYSTEM="1")
            problem = ""
            for step in lab.get("setup", []):
                cmd = [stage.expand(a, cwd, fixture) for a in step]
                code, out, to = _run_plain(build_box(cmd), build, setup_env, None, 300)
                if code != 0:
                    problem = "setup step %r failed (exit %s): %s" % (step, code, out[-400:])
                    break
            if not problem:
                _plant(stage, build, cwd, lab.get("files", {}), fixture)
                if stage.fired():
                    problem = "canary fired during setup"
            if not problem and not in_place:
                problem = _deliver(lab["arrives"], build, fixture, setup_env, build_box) or ""
                if not problem and stage.fired():
                    problem = "canary fired during delivery (%s)" % DELIVERY[lab["arrives"]]
            if not problem:
                os.makedirs(cwd, exist_ok=True)
                prep_env = dict(_merged_env(stage, fixture, False, tool, lab), GIT_CONFIG_NOSYSTEM="1")
                for step in lab.get("prepare", []):
                    cmd = [stage.expand(a, cwd, fixture) for a in step]
                    code, out, to = _run_plain(build_box(cmd), fixture, prep_env, None, 300)
                    if code != 0:
                        problem = "prepare step %r failed (exit %s): %s" % (step, code, out[-400:])
                        break
                if not problem and stage.fired():
                    problem = "canary fired during prepare: " + stage.scrub(stage.evidence())
            if problem:
                rr.update(status="error", error=stage.scrub(problem))
                result["runs"].append(rr)
                continue

            env = _merged_env(stage, cwd, real_home, tool, lab, run)
            cmd = box(_command(run, stage, cwd, fixture))
            timeout = run.get("timeout", 120)
            home_before = None if real_home else _files_under(stage.home)
            t0 = time.time()
            typed = stage.expand(run["stdin"], cwd, fixture) if "stdin" in run else None
            if run.get("pty"):
                code, out, timed_out = _run_pty(cmd, cwd, env, typed, timeout, run.get("linger", LINGER))
            else:
                code, out, timed_out = _run_plain(cmd, cwd, env, typed, timeout, run.get("linger", LINGER))
            secs = round(time.time() - t0, 2)
            time.sleep(0.05)   # a detached child may still be writing the log
            if code == 97 and "inert-sandbox:" in out:
                rr.update(status="error", error="sandbox could not be set up: " + out.strip()[-200:])
                result["runs"].append(rr)
                continue
            if not _is_char_device("/dev/null"):
                _restore_devnull()
                rr.update(status="error", error="the command replaced or removed /dev/null (restored). "
                                                "Do not point a tool that rewrites its config at /dev/null.")
                result["runs"].append(rr)
                continue
            verdict = "fires" if stage.fired() else "inert"
            if verdict == "inert" and (timed_out or code in (126, 127)):
                why = ("timed out after %ss before the canary ran" % timeout if timed_out
                       else "the command could not be started (exit %s)" % code)
                rr.update(status="error", error="%s; no verdict. Output: %s" % (why, stage.scrub(out)[-300:]))
                result["runs"].append(rr)
                continue
            expect = run.get("expect")
            rr.update(verdict=verdict, exit=code, secs=secs, timed_out=timed_out,
                      status="new" if expect is None else ("ok" if expect == verdict else "CHANGED"),
                      evidence=stage.scrub(stage.evidence()),
                      output=stage.scrub(out)[-OUTPUT_TAIL:])
            if home_before is not None:
                left = _summarise_paths(_files_under(stage.home) - home_before)
                if left:
                    rr["home_writes"] = left
            if "match" in run:
                rr["matched"] = re.search(run["match"], out) is not None
                if not rr["matched"] and rr["status"] == "ok":
                    rr["status"] = "CHANGED"     # same verdict, but the tool no longer says what it said
            if keep:
                rr["kept"] = stage.root
            result["runs"].append(rr)
        finally:
            if not keep:
                stage.cleanup()
    return result


def run_probe(doc: dict, probe: dict, layout: str = "outside", real_home: bool = False) -> dict:
    """Trace one command in an empty directory and summarise what it looked for."""
    tool = doc["tool"]
    if layout not in LAYOUTS:
        raise LabError("layout must be one of %s" % ", ".join(LAYOUTS))
    res = {"id": probe["id"], "layout": layout, "command": shown(probe)}
    if real_home and touches_user_state(probe):
        res.update(status="skipped", skip_reason=NEEDS_EMPTY_HOME, needs_empty_home=True)
        return res
    miss = _missing(tool, probe) or (None if shutil.which("strace") else "strace")
    if miss:
        res.update(status="skipped", skip_reason="%s not found on PATH" % miss)
        return res
    stage = Stage(layout)
    try:
        env = _merged_env(stage, stage.cwd, real_home, tool, probe)
        cmd = _command(probe, stage, stage.cwd, stage.cwd)
        trace_file = os.path.join(stage.root, "canary", "trace.txt")
        stdin = stage.expand(probe["stdin"], stage.cwd, stage.cwd) if "stdin" in probe else None
        box, boxed = _boxer(tool, stage, real_home)
        res["sandbox"] = boxed
        r = run_traced(cmd, stage.cwd, env, trace_file, timeout=probe.get("timeout", 120),
                       stdin=stdin.encode() if stdin else None, wrap=box)
        s = summarize(r["events"], cwd=stage.cwd, stage_root=stage.root, home=stage.home)
        execs = []
        for e in r["events"]:
            if e.syscall in ("execve", "execveat") and e.ok:
                name = os.path.basename(e.path)
                if name not in execs:
                    execs.append(name)
        res.update(status="ok", exit=r["exit"], timed_out=r["timed_out"], programs=execs[1:],  # [0] is strace's target
                   output=stage.scrub(r["stdout"] + r["stderr"])[-400:], **s)
    finally:
        stage.cleanup()
    return res
