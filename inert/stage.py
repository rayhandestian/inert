"""A throwaway directory tree to run one command in.

    <root>/                 fresh temp dir (ancestors: the system temp dir, then /)
        home/               HOME for the command, empty
        canary/             the canary script and its log live here, outside the fixture
        w/p2/p1/cwd/        layout "outside": the working directory is not under HOME
    <root>/home/src/p1/cwd/ layout "inside":  the working directory is under HOME

The working directory is always three levels below something empty, so a tool
that walks up looking for configuration shows up clearly in a trace.
"""
from __future__ import annotations

import os
import re
import shutil
import stat
import tempfile

LAYOUTS = ("outside", "inside")

CANARY_SH = """#!/bin/sh
# inert canary. It records that something executed it, and does nothing else.
{
  printf 'hit argv0=%s args=%s\\n' "$0" "$*"
  printf 'parent: '; tr '\\0' ' ' < "/proc/$PPID/cmdline" 2>/dev/null; echo
} >> '__LOG__' 2>/dev/null
exit 0
"""


# Variables an isolated run may inherit: where things are, how to reach the
# network, and nothing that configures a tool's behaviour.
_KEEP_EXACT = {"PATH", "TZ", "TMPDIR", "USER", "LOGNAME", "SHELL", "HOSTNAME",
               "JAVA_HOME", "RUSTUP_HOME", "GOROOT", "RBENV_ROOT", "PYENV_ROOT", "NVM_DIR", "BUN_INSTALL"}
# "How to reach the network": http_proxy, HTTPS_PROXY, no_proxy,
# npm_config_https_proxy and the like (but not GOPROXY, which is a setting of
# the tool), and the certificate bundle variables. The caller's locale is not
# passed: labs match the messages tools print, and those are the English ones.
_KEEP_RE = re.compile(r"(^|_)(https?|ftp|all|no)_?proxy$|CA_BUNDLE|CAINFO|CACERTS|CA_CERTS"
                      r"|CERT_FILE$|CERT_DIR$|_CERT$|_CERTS$", re.I)


# Variables that are never passed on, even with the caller's own environment:
# they point a tool at some other place (a repository, an index, a search path
# for cd), so a command meant for the fixture would act on that place instead.
NEVER_PASS = {"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
              "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR", "GIT_NAMESPACE", "GIT_CONFIG",
              "CDPATH", "OLDPWD"}


def keep_var(name: str) -> bool:
    return name in _KEEP_EXACT or _KEEP_RE.search(name) is not None


def _network_fragments() -> list:
    """Values (and comma-separated parts) of the proxy and certificate variables, longest first."""
    out = set()
    for k, v in os.environ.items():
        if k not in _KEEP_EXACT and _KEEP_RE.search(k) and not k.upper().startswith("LC_"):
            for part in [v] + re.split(r"[,;\s]+", v):
                part = part.strip()
                if len(part) >= 8 and part not in ("localhost", "127.0.0.1"):
                    out.add(part)
    return sorted(out, key=len, reverse=True)


class Stage:
    def __init__(self, layout: str = "outside", base: str | None = None):
        if layout not in LAYOUTS:
            raise ValueError("layout must be one of %r" % (LAYOUTS,))
        self.layout = layout
        self.root = os.path.realpath(tempfile.mkdtemp(prefix="inert.", dir=base))
        self.home = os.path.join(self.root, "home")
        self.cwd = (os.path.join(self.root, "w", "p2", "p1", "cwd") if layout == "outside"
                    else os.path.join(self.home, "src", "p1", "cwd"))
        os.makedirs(self.home)
        os.makedirs(self.cwd)
        cdir = os.path.join(self.root, "canary")
        os.makedirs(cdir)
        self.canary = os.path.join(cdir, "hit")
        self.canary_log = os.path.join(cdir, "hits.log")
        self.marker = os.path.join(cdir, "marker")
        with open(self.canary, "w") as fh:
            fh.write(CANARY_SH.replace("__LOG__", self.canary_log))
        os.chmod(self.canary, 0o755)

    # -- environment ---------------------------------------------------
    def env(self, cwd: str | None = None, extra: dict | None = None, real_home: bool = False) -> dict:
        """The environment for a run.

        By default this is a short allowlist of the caller's variables plus an
        empty HOME, so that settings such as GIT_EDITOR, PAGER or npm_config_*
        on the measuring machine cannot change a verdict. With ``real_home``
        the caller's environment and HOME are used untouched, which is what
        you want when the question is "what happens on *my* setup".
        """
        if real_home:
            env = {k: v for k, v in os.environ.items() if k not in NEVER_PASS}
        else:
            env = {k: v for k, v in os.environ.items() if keep_var(k)}
            env["HOME"] = self.home
            env["TERM"] = "xterm-256color"
            env["LANG"] = "C.UTF-8"
            real = os.path.expanduser("~")
            # rustup's toolchains live under the real HOME and still have to be
            # found. CARGO_HOME is not passed: it holds user-level Cargo config.
            if "RUSTUP_HOME" not in env and os.path.isdir(os.path.join(real, ".rustup")):
                env["RUSTUP_HOME"] = os.path.join(real, ".rustup")
        env["PWD"] = cwd or self.cwd
        env.pop("OLDPWD", None)
        for k, v in (extra or {}).items():
            env[k] = self.expand(v, cwd)
        return env

    # -- placeholders --------------------------------------------------
    def expand(self, text: str, cwd: str | None = None, fixture: str | None = None) -> str:
        return (text.replace("{{CANARY}}", self.canary)
                    .replace("{{MARKER}}", self.marker)
                    .replace("{{ROOT}}", fixture or self.cwd)
                    .replace("{{CWD}}", cwd or self.cwd)
                    .replace("{{HOME}}", self.home)
                    .replace("{{REAL_HOME}}", os.path.expanduser("~")))

    # -- what gets written down ----------------------------------------
    def scrub(self, text: str) -> str:
        """Recorded output: the stage path by name, and none of this machine's network settings.

        Proxy and certificate variables are passed through so tools can work,
        and some tools print them (`yarn config list`). They say nothing about
        the tool and something about the machine, so they are replaced.
        """
        for frag in _network_fragments():
            text = text.replace(frag, "<redacted>")
        return text.replace(self.root, "<stage>")

    # -- verdict -------------------------------------------------------
    def fired(self) -> bool:
        return os.path.exists(self.marker) or (
            os.path.exists(self.canary_log) and os.path.getsize(self.canary_log) > 0)

    def evidence(self) -> str:
        parts = []
        if os.path.exists(self.canary_log):
            with open(self.canary_log, "r", errors="replace") as fh:
                parts.append(fh.read().strip())
        if os.path.exists(self.marker):
            parts.append("marker file created")
        return "\n".join(parts)

    def cleanup(self) -> None:
        def onerror(func, path, exc):
            try:
                os.chmod(path, stat.S_IRWXU)
                func(path)
            except OSError:
                pass
        shutil.rmtree(self.root, onerror=onerror)
