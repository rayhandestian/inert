"""A read-only view of the machine for everything a lab runs.

Labs run real tools, often as root, in directories built to make those tools do
unexpected things. Two early labs damaged the machine they ran on (see
docs/MAKING-OF.md). Since then every command the harness starts for a lab runs
in its own mount namespace where the whole file system is read-only except
scratch space: the temp directory (which holds the stage), /dev/shm, and any
path a lab file lists under ``[tool] writable``.

This needs ``unshare -m``, which in practice means Linux and root (a
container). Elsewhere the harness runs without it and says so. It is a
seat belt for the measuring machine, not a security boundary: the command can
still read everything and use the network.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile

mode = "auto"          # "auto" | "on" | "off"; set by the command line
_available = None

# $@ = writable paths, "--", command…
_SCRIPT = r'''
fail() { echo "inert-sandbox: $1" >&2; exit 97; }
keep=""
is_kept() {
  old=$IFS; IFS='
'
  for w in $keep; do
    case "$1" in "$w"|"$w"/*) IFS=$old; return 0;; esac
  done
  IFS=$old; return 1
}
mount --make-rprivate / 2>/dev/null || fail "cannot make mounts private"
while [ "$#" -gt 0 ] && [ "$1" != "--" ]; do
  if [ -e "$1" ]; then
    mount --bind "$1" "$1" 2>/dev/null || fail "cannot keep $1 writable"
    keep="$keep
$1"
  fi
  shift
done
[ "$#" -gt 1 ] || fail "no command"
shift
mount -o remount,ro,bind / 2>/dev/null || fail "cannot make / read-only"
while read -r _dev mp fstype _rest; do
  mp=$(printf '%b' "$mp")
  case "$fstype" in
    proc|sysfs|devpts|mqueue|cgroup|cgroup2|securityfs|debugfs|tracefs|bpf|pstore|binfmt_misc|fusectl|configfs|hugetlbfs) continue;;
  esac
  case "$mp" in /|/dev/shm|/dev/pts) continue;; esac
  is_kept "$mp" && continue
  mount -o remount,ro,bind "$mp" 2>/dev/null || true
done < /proc/self/mounts
# The working directory was opened before the mounts changed and still points
# at the old, now read-only, view. Enter it again through the new one.
here=$(pwd -P) && cd "$here" 2>/dev/null || fail "cannot re-enter the working directory"
unset OLDPWD
exec "$@"
'''


def scratch() -> list:
    """Paths that stay writable for every run."""
    out = []
    for p in (tempfile.gettempdir(), "/tmp", "/var/tmp"):
        if p not in out:
            out.append(p)
    return out


def wrap(cmd: list, writable: list | None = None) -> list:
    """The command line that runs ``cmd`` inside the sandbox."""
    return ["unshare", "-m", "sh", "-c", _SCRIPT, "inert-sandbox"] + scratch() + list(writable or []) + ["--"] + list(cmd)


def available() -> bool:
    """True if a trial run inside the sandbox works on this machine."""
    global _available
    if _available is None:
        _available = False
        if sys.platform.startswith("linux") and shutil.which("unshare") and shutil.which("mount"):
            try:
                p = subprocess.run(wrap(["true"]), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, timeout=30)
                _available = p.returncode == 0
            except (OSError, subprocess.TimeoutExpired):
                _available = False
    return _available


def active() -> bool:
    if mode == "off":
        return False
    if mode == "on" and not available():
        raise RuntimeError("--sandbox on, but `unshare -m` does not work here (it needs Linux and root)")
    return available()
