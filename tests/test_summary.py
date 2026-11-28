"""Turning file events into "what did it look for, and how far up"."""
from inert.trace import Event, summarize

STAGE = "/tmp/inert.x"
CWD = STAGE + "/w/p2/p1/cwd"
HOME = STAGE + "/home"


def ev(path, ok=False, syscall="openat", errno="ENOENT"):
    return Event(pid=1, syscall=syscall, path=path, ok=ok, errno=None if ok else errno)


def summ(events):
    return summarize(events, cwd=CWD, stage_root=STAGE, home=HOME)


def test_probe_inside_cwd_is_recorded_relative():
    s = summ([ev(CWD + "/.git"), ev(CWD + "/.git/config")])
    assert sorted(s["cwd"]) == [".git", ".git/config"]
    assert s["cwd"][".git"]["found"] is False
    assert s["cwd"][".git"]["calls"] == ["openat"]


def test_cwd_itself_is_not_a_probe_but_listing_is_flagged():
    s = summ([ev(CWD, ok=True, syscall="newfstatat"), ev(CWD, ok=True, syscall="getdents64")])
    assert s["cwd"] == {}
    assert s["lists_cwd"] is True


def test_probe_in_parent_is_level_one():
    s = summ([ev(STAGE + "/w/p2/p1/.git")])
    assert s["up"] == {".git": [1]}


def test_levels_accumulate_per_name():
    s = summ([
        ev(CWD + "/.git"),
        ev(STAGE + "/w/p2/p1/.git"),
        ev(STAGE + "/w/p2/.git"),
        ev(STAGE + "/w/.git"),
        ev(STAGE + "/.git"),
    ])
    assert s["up"] == {".git": [1, 2, 3, 4]}


def test_ancestor_directories_themselves_are_not_probes():
    # realpath()-style walks stat every component on the way down.
    s = summ([ev(STAGE + "/w/p2", ok=True), ev(STAGE + "/w", ok=True), ev("/tmp", ok=True), ev("/", ok=True)])
    assert s["up"] == {} and s["cwd"] == {}


def test_outside_the_stage_only_names_already_probed_lower_count():
    # /tmp/.git continues the walk; /usr/lib/x.so is just the loader.
    s = summ([ev(CWD + "/.git"), ev("/tmp/.git"), ev("/.git"), ev("/usr/lib/x.so", ok=True)])
    assert s["up"] == {".git": [5, 6]}
    assert s["reaches_root"] == [".git"]


def test_home_is_not_part_of_the_upward_walk_when_it_is_a_sibling():
    s = summ([ev(HOME + "/.gitconfig"), ev(HOME + "/.config/git/config")])
    assert s["up"] == {} and s["cwd"] == {}
    assert sorted(s["home"]) == [".config/git/config", ".gitconfig"]


def test_found_is_true_if_any_call_succeeded():
    s = summ([ev(CWD + "/a"), ev(CWD + "/a", ok=True, syscall="statx")])
    assert s["cwd"]["a"]["found"] is True
    assert s["cwd"]["a"]["calls"] == ["openat", "statx"]


def test_exec_of_a_path_inside_cwd_is_listed():
    events = [Event(pid=2, syscall="execve", path=CWD + "/tool", ok=False, errno="ENOENT", argv=["tool"])]
    s = summ(events)
    assert s["exec_in_tree"] == [{"path": "tool", "level": 0, "ok": False}]


def test_when_home_is_an_ancestor_its_level_is_reported():
    home = STAGE + "/home"
    cwd = home + "/src/p1/cwd"
    s = summarize([ev(home + "/src/p1/.x"), ev(home + "/.x")], cwd=cwd, stage_root=STAGE, home=home)
    assert s["up"] == {".x": [1, 3]}
    assert s["home_level"] == 3


def test_listing_a_parent_directory_is_recorded_by_level():
    s = summ([ev(STAGE + "/w/p2/p1", ok=True, syscall="getdents64"), ev(STAGE + "/w", ok=True, syscall="getdents64")])
    assert s["lists_up"] == [1, 3]


def test_the_number_of_levels_above_is_recorded():
    assert summ([])["levels"] == 6
