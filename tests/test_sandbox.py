"""The read-only sandbox: a run may write to scratch space and nowhere else."""
import os
import stat
import subprocess
import textwrap
import uuid

import pytest

from inert import sandbox
from inert.labs import load_tool, run_lab

pytestmark = pytest.mark.skipif(not sandbox.available(), reason="needs unshare -m (Linux, root)")


@pytest.fixture
def outside(request):
    """A directory that is writable normally and is not scratch space.

    It has to be outside the temp directories, so it is made in the home
    directory of whoever runs the tests, under a random name, and removed
    again. These tests only run where the sandbox does (Linux, root).
    """
    path = os.path.join(os.path.expanduser("~"), ".inert-sandbox-test-" + uuid.uuid4().hex[:8])
    os.makedirs(path)
    yield path
    subprocess.run(["rm", "-rf", path])


def run(cmd, writable=()):
    return subprocess.run(sandbox.wrap(["sh", "-c", cmd], list(writable)), stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, timeout=60)


def test_a_wrapped_command_cannot_write_outside_scratch_space(outside):
    p = run("touch '%s/x'" % outside)
    assert p.returncode != 0 and b"Read-only file system" in p.stdout
    assert os.listdir(outside) == []


def test_a_wrapped_command_can_write_in_the_temp_directory(tmp_path):
    p = run("echo hi > '%s/x'" % tmp_path)
    assert p.returncode == 0
    assert (tmp_path / "x").read_text() == "hi\n"


def test_relative_paths_in_a_scratch_working_directory_are_writable(tmp_path):
    p = subprocess.run(sandbox.wrap(["sh", "-c", "echo hi > rel.txt"]), cwd=str(tmp_path),
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
    assert p.returncode == 0, p.stdout
    assert (tmp_path / "rel.txt").read_text() == "hi\n"


def test_a_path_listed_as_writable_stays_writable(outside):
    p = run("echo hi > '%s/x'" % outside, writable=[outside])
    assert p.returncode == 0 and os.listdir(outside) == ["x"]


def test_device_nodes_still_work_but_cannot_be_removed():
    # Only try to remove /dev/null once we have seen that /dev really is read-only.
    p = run("touch /dev/inert-probe 2>/dev/null && { rm -f /dev/inert-probe; exit 3; }; "
            "echo data > /dev/null || exit 4; rm -f /dev/null 2>/dev/null; test -c /dev/null")
    assert p.returncode == 0, p.stdout
    assert stat.S_ISCHR(os.stat("/dev/null").st_mode)


def test_the_exit_status_of_the_command_is_passed_through():
    assert run("exit 7").returncode == 7


def test_a_lab_run_is_sandboxed_and_says_so(tmp_path, outside):
    p = tmp_path / "t.toml"
    p.write_text(textwrap.dedent("""
        [tool]
        id = "sh"
        name = "sh"
        version = ["sh", "-c", "echo 1"]
        [[lab]]
        id = "escape"
        title = "a run that tries to write outside its stage"
        arrives = "ancestor"
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "write"
        intent = "build"
        sh = "touch '%s/leak'; . ./plant.sh"
    """ % outside))
    doc = load_tool(str(p))
    r = run_lab(doc, doc["lab"][0])
    assert r["sandbox"] is True
    assert r["runs"][0]["verdict"] == "fires"        # the measurement itself is unaffected
    assert os.listdir(outside) == []                 # but the write did not happen


def _cache_lab(tmp_path, target):
    p = tmp_path / "t.toml"
    p.write_text(textwrap.dedent("""
        [tool]
        id = "sh"
        name = "sh"
        version = ["sh", "-c", "echo 1"]
        writable = ["%s"]
        [[lab]]
        id = "cache"
        title = "a tool with a shared cache"
        arrives = "ancestor"
        [[lab.run]]
        id = "write"
        intent = "build"
        sh = "echo ok > '%s/entry'"
    """ % (target, target)))
    return load_tool(str(p))


def test_a_writable_path_of_a_tool_that_exists_is_left_writable(tmp_path, outside):
    target = os.path.join(outside, "cache")
    os.makedirs(target)
    doc = _cache_lab(tmp_path, target)
    r = run_lab(doc, doc["lab"][0])
    assert r["runs"][0]["exit"] == 0
    assert os.listdir(target) == ["entry"]


def test_a_writable_path_of_a_tool_that_does_not_exist_is_not_created(tmp_path, outside):
    target = os.path.join(outside, "cache")
    doc = _cache_lab(tmp_path, target)
    r = run_lab(doc, doc["lab"][0])
    assert r["runs"][0]["exit"] != 0          # nowhere to write, and nothing was made for it
    assert os.listdir(outside) == []


def test_with_the_real_home_the_home_directory_stays_writable_but_the_system_does_not(tmp_path, outside, monkeypatch):
    # `outside` stands in for the home directory: it is not scratch space, and /usr is not either.
    monkeypatch.setenv("HOME", outside)
    p = tmp_path / "t.toml"
    p.write_text(textwrap.dedent("""
        [tool]
        id = "sh"
        name = "sh"
        version = ["sh", "-c", "echo 1"]
        real_home_ok = true
        [[lab]]
        id = "realhome"
        title = "auditing with your own HOME"
        arrives = "ancestor"
        [[lab.run]]
        id = "write"
        intent = "inspect"
        sh = "echo ok > '%s/cache-entry'; touch /usr/inert-probe 2>&1; true"
    """ % outside))
    doc = load_tool(str(p))
    r = run_lab(doc, doc["lab"][0], real_home=True)
    assert os.listdir(outside) == ["cache-entry"]
    assert "Read-only file system" in r["runs"][0]["output"]
    assert not os.path.exists("/usr/inert-probe")
