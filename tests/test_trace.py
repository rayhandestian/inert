"""Parsing strace output into file events.

The canned lines below are copied from real `strace -f -y` output (6.8).
"""
from inert.trace import parse_trace


def paths(events, syscall=None):
    return [e.path for e in events if syscall is None or e.syscall == syscall]


def test_relative_path_resolves_against_annotated_cwd():
    text = '399   openat(AT_FDCWD</w/cwd>, "nothere", O_RDONLY) = -1 ENOENT (No such file or directory)\n'
    (e,) = parse_trace(text, start_cwd="/elsewhere")
    assert (e.pid, e.syscall, e.path, e.ok, e.errno) == (399, "openat", "/w/cwd/nothere", False, "ENOENT")


def test_absolute_path_ignores_dirfd():
    text = '7 newfstatat(AT_FDCWD</w/cwd>, "/etc/passwd", {st_mode=S_IFREG|0644, st_size=1, ...}, 0) = 0\n'
    (e,) = parse_trace(text, start_cwd="/w/cwd")
    assert e.path == "/etc/passwd" and e.ok and e.errno is None


def test_relative_path_resolves_against_real_dirfd():
    text = '7 openat(3</w/cwd/sub>, "x", O_RDONLY|O_CLOEXEC) = 4</w/cwd/sub/x>\n'
    (e,) = parse_trace(text, start_cwd="/w/cwd")
    assert e.path == "/w/cwd/sub/x" and e.ok


def test_legacy_syscall_uses_start_cwd():
    text = '7 access("cfg", R_OK) = -1 ENOENT (No such file or directory)\n'
    (e,) = parse_trace(text, start_cwd="/w/cwd")
    assert e.path == "/w/cwd/cfg"


def test_chdir_changes_cwd_for_later_legacy_calls():
    text = (
        '7 chdir("/tmp")                     = 0\n'
        '7 access("f", R_OK) = -1 ENOENT (No such file or directory)\n'
        '7 chdir("..")                     = 0\n'
        '7 access("g", R_OK) = -1 ENOENT (No such file or directory)\n'
    )
    events = parse_trace(text, start_cwd="/w/cwd")
    assert paths(events, "access") == ["/tmp/f", "/g"]


def test_failed_chdir_does_not_change_cwd():
    text = (
        '7 chdir("/nope")                     = -1 ENOENT (No such file or directory)\n'
        '7 access("f", R_OK) = -1 ENOENT (No such file or directory)\n'
    )
    assert paths(parse_trace(text, start_cwd="/w/cwd"), "access") == ["/w/cwd/f"]


def test_annotated_cwd_overrides_tracked_cwd():
    # The tracer may miss a chdir (e.g. fchdir); AT_FDCWD<...> is the truth.
    text = (
        '7 statx(AT_FDCWD</real>, "a", AT_STATX_SYNC_AS_STAT, STATX_MODE, 0x7ffd) = -1 ENOENT (No such file or directory)\n'
        '7 access("b", R_OK) = -1 ENOENT (No such file or directory)\n'
    )
    assert paths(parse_trace(text, start_cwd="/w/cwd")) == ["/real/a", "/real/b"]


def test_child_inherits_cwd_at_fork():
    text = (
        '7 chdir("/p")                     = 0\n'
        '7 clone(child_stack=NULL, flags=CLONE_CHILD_CLEARTID|SIGCHLD, child_tidptr=0x7f) = 8\n'
        '7 chdir("/q")                     = 0\n'
        '8 access("f", R_OK) = -1 ENOENT (No such file or directory)\n'
    )
    assert paths(parse_trace(text, start_cwd="/w"), "access") == ["/p/f"]


def test_unfinished_and_resumed_lines_are_joined():
    text = (
        '398   vfork( <unfinished ...>\n'
        '399   execve("/usr/bin/cat", ["cat", "nothere"], 0x55b46035f188 /* 227 vars */ <unfinished ...>\n'
        '398   <... vfork resumed>)              = 399\n'
        '399   <... execve resumed>)             = 0\n'
        '399   access("f", R_OK) = -1 ENOENT (No such file or directory)\n'
    )
    events = parse_trace(text, start_cwd="/w")
    (ex,) = [e for e in events if e.syscall == "execve"]
    assert ex.pid == 399 and ex.path == "/usr/bin/cat" and ex.ok
    assert ex.argv == ["cat", "nothere"]
    # 399 was created by the resumed vfork and inherited /w
    assert paths(events, "access") == ["/w/f"]


def test_readlink_buffer_is_not_a_path():
    text = '7 readlink("/proc/self/exe", "/usr/bin/git", 4095) = 12\n'
    assert paths(parse_trace(text, start_cwd="/w")) == ["/proc/self/exe"]


def test_symlink_target_is_not_a_path():
    text = '7 symlink("../target", "link") = 0\n'
    assert paths(parse_trace(text, start_cwd="/w")) == ["/w/link"]


def test_rename_reports_both_paths():
    text = '7 rename("a", "b") = 0\n'
    assert paths(parse_trace(text, start_cwd="/w")) == ["/w/a", "/w/b"]


def test_getcwd_is_not_a_probe():
    text = '7 getcwd("/w/cwd", 4096) = 8\n'
    assert parse_trace(text, start_cwd="/w/cwd") == []


def test_dot_segments_are_collapsed_without_touching_symlinks():
    text = '7 openat(AT_FDCWD</w/cwd>, "../x/./y", O_RDONLY) = -1 ENOENT (No such file or directory)\n'
    assert paths(parse_trace(text, start_cwd="/w/cwd")) == ["/w/x/y"]


def test_string_escapes_are_decoded():
    text = '7 access("a\\"b\\303\\251\\n", F_OK) = -1 ENOENT (No such file or directory)\n'
    assert paths(parse_trace(text, start_cwd="/w")) == ['/w/a"bé\n']


def test_signal_and_exit_lines_are_ignored():
    text = (
        '398   --- SIGCHLD {si_signo=SIGCHLD, si_code=CLD_EXITED, si_pid=399} ---\n'
        '399   +++ exited with 1 +++\n'
    )
    assert parse_trace(text, start_cwd="/w") == []


def test_directory_listing_is_reported():
    text = '7 getdents64(3</w/cwd>, 0x55d /* 2 entries */, 32768) = 48\n'
    (e,) = parse_trace(text, start_cwd="/w/cwd")
    assert e.syscall == "getdents64" and e.path == "/w/cwd" and e.ok


def test_comma_inside_string_does_not_split_arguments():
    text = '7 openat(AT_FDCWD</w>, "a,b", O_RDONLY) = -1 ENOENT (No such file or directory)\n'
    assert paths(parse_trace(text, start_cwd="/w")) == ["/w/a,b"]


def test_truncated_string_is_marked():
    text = '7 access("abc"..., F_OK) = -1 ENOENT (No such file or directory)\n'
    (e,) = parse_trace(text, start_cwd="/w")
    assert e.truncated and e.path == "/w/abc"


def test_a_child_seen_before_its_fork_returns_inherits_the_parents_directory():
    text = (
        '7 chdir("/p")                     = 0\n'
        '7 clone(child_stack=NULL, flags=CLONE_CHILD_CLEARTID|SIGCHLD <unfinished ...>\n'
        '8 access("f", R_OK) = -1 ENOENT (No such file or directory)\n'
        '7 <... clone resumed>, child_tidptr=0x7f) = 8\n'
    )
    assert paths(parse_trace(text, start_cwd="/w"), "access") == ["/p/f"]
