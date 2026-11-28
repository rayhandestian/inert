"""The lab runner: plant files, run a command, see whether the canary fired.

These use /bin/sh as the "tool" so they run anywhere.
"""
import textwrap

import pytest

from inert.labs import LabError, load_tool, run_lab, run_probe
from inert.trace import have_strace


def tool(tmp_path, body):
    p = tmp_path / "t.toml"
    p.write_text(textwrap.dedent(body))
    return load_tool(str(p))


BASE = """
    [tool]
    id = "sh"
    name = "POSIX shell"
    version = ["sh", "-c", "echo sh-test 1.0"]
"""


REVIEWED = BASE + """    real_home_ok = true
"""


def one(tmp_path, lab_body):
    t = tool(tmp_path, BASE + lab_body)
    return run_lab(t, t["lab"][0])


def test_sourcing_a_planted_file_fires(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "source"
        title = "sourcing a planted script"
        arrives = "clone"
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "dot"
        intent = "build"
        argv = ["sh", "-c", ". ./plant.sh"]
        expect = "fires"
    """)
    (run,) = r["runs"]
    assert run["verdict"] == "fires" and run["status"] == "ok"


def test_not_touching_the_planted_file_is_inert(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "ignore"
        title = "planted but never read"
        arrives = "clone"
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "true"
        intent = "inspect"
        argv = ["sh", "-c", "true"]
    """)
    assert r["runs"][0]["verdict"] == "inert" and r["runs"][0]["status"] == "new"


def test_marker_placeholder_counts_as_firing(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "marker"
        title = "payload writes the marker itself"
        arrives = "clone"
        [lab.files]
        "p.sh" = "touch '{{MARKER}}'\\n"
        [[lab.run]]
        id = "run"
        intent = "build"
        argv = ["sh", "./p.sh"]
    """)
    assert r["runs"][0]["verdict"] == "fires"
    assert r["runs"][0]["status"] == "new"      # no expectation recorded yet


def test_mismatch_with_expectation_is_reported_as_changed(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "changed"
        title = "expectation is wrong on purpose"
        arrives = "clone"
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "true"
        intent = "inspect"
        argv = ["sh", "-c", "true"]
        expect = "fires"
    """)
    assert r["runs"][0]["verdict"] == "inert" and r["runs"][0]["status"] == "CHANGED"


def test_each_run_gets_a_fresh_fixture(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "fresh"
        title = "first run deletes the plant"
        arrives = "clone"
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "delete"
        intent = "build"
        argv = ["sh", "-c", "rm plant.sh"]
        [[lab.run]]
        id = "source"
        intent = "build"
        argv = ["sh", "-c", ". ./plant.sh"]
    """)
    assert [x["verdict"] for x in r["runs"]] == ["inert", "fires"]


def test_setup_runs_before_planting_and_append_adds_to_its_output(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "append"
        title = "append to a file made by setup"
        arrives = "archive"
        setup = [["sh", "-c", "echo '# made by setup' > cfg.sh"]]
        [lab.files]
        "cfg.sh" = { append = "{{CANARY}}\\n" }
        [[lab.run]]
        id = "source"
        intent = "build"
        sh = "grep -q 'made by setup' cfg.sh && . ./cfg.sh"
    """)
    assert r["runs"][0]["verdict"] == "fires"


def test_mode_makes_a_planted_file_executable(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "mode"
        title = "executable plant"
        arrives = "archive"
        [lab.files]
        "hook" = { content = "#!/bin/sh\\n{{CANARY}}\\n", mode = "755" }
        [[lab.run]]
        id = "exec"
        intent = "build"
        argv = ["./hook"]
    """)
    assert r["runs"][0]["verdict"] == "fires"


def test_cwd_runs_in_a_subdirectory_of_the_fixture(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "sub"
        title = "plant is in an ancestor of where the command runs"
        arrives = "ancestor"
        cwd = "a/b"
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "up"
        intent = "build"
        sh = ". ../../plant.sh"
    """)
    assert r["runs"][0]["verdict"] == "fires"


def test_home_is_isolated_by_default(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "home"
        title = "HOME points into the stage"
        arrives = "clone"
        [[lab.run]]
        id = "echo"
        intent = "inspect"
        sh = "echo HOME=$HOME"
    """)
    # the stage root is replaced by <stage> in recorded output
    assert r["runs"][0]["output"] == "HOME=<stage>/home\n"


def test_evidence_names_the_process_that_ran_the_canary(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "evidence"
        title = "who ran it"
        arrives = "clone"
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "dot"
        intent = "build"
        argv = ["sh", "-c", ". ./plant.sh; true"]
    """)
    assert "sh -c . ./plant.sh; true" in r["runs"][0]["evidence"]


def test_missing_tool_is_skipped_not_failed(tmp_path):
    t = tool(tmp_path, """
        [tool]
        id = "nope"
        name = "Not installed"
        version = ["definitely-not-a-real-binary-xyz", "--version"]
        [[lab]]
        id = "x"
        title = "never runs"
        arrives = "clone"
        [[lab.run]]
        id = "y"
        intent = "inspect"
        argv = ["definitely-not-a-real-binary-xyz"]
    """)
    r = run_lab(t, t["lab"][0])
    assert r["runs"][0]["status"] == "skipped"
    assert "definitely-not-a-real-binary-xyz" in r["runs"][0]["skip_reason"]


def test_timeout_is_reported(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "slow"
        title = "command hangs"
        arrives = "clone"
        [[lab.run]]
        id = "sleep"
        intent = "inspect"
        argv = ["sleep", "30"]
        timeout = 1
    """)
    assert r["runs"][0]["status"] == "error" and "timed out" in r["runs"][0]["error"]


def test_pty_run_can_answer_a_prompt(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "pty"
        title = "only fires when a terminal is attached and the user says yes"
        arrives = "clone"
        [lab.files]
        "ask.sh" = "test -t 0 || exit 3\\nprintf 'trust? '\\nread a\\n[ \\"$a\\" = y ] && {{CANARY}}\\n"
        [[lab.run]]
        id = "yes"
        intent = "build"
        argv = ["sh", "./ask.sh"]
        pty = true
        stdin = "y\\n"
        expect = "fires"
        [[lab.run]]
        id = "no-terminal"
        intent = "build"
        argv = ["sh", "./ask.sh"]
        expect = "inert"
    """)
    assert [x["status"] for x in r["runs"]] == ["ok", "ok"]
    assert "trust?" in r["runs"][0]["output"]


def test_match_records_whether_the_output_contained_the_gate_message(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "gate"
        title = "tool refuses and says so"
        arrives = "clone"
        [[lab.run]]
        id = "refuse"
        intent = "inspect"
        sh = "echo 'refusing to load untrusted config' >&2"
        expect = "inert"
        match = "refusing to load"
    """)
    assert r["runs"][0]["matched"] is True


@pytest.mark.parametrize("bad, msg", [
    ('[[lab]]\nid = "a"\ntitle = "t"\narrives = "teleport"\n[[lab.run]]\nid = "r"\nintent = "inspect"\nargv = ["true"]\n', "arrives"),
    ('[[lab]]\nid = "a"\ntitle = "t"\narrives = "clone"\n[[lab.run]]\nid = "r"\nintent = "peek"\nargv = ["true"]\n', "intent"),
    ('[[lab]]\nid = "a"\ntitle = "t"\narrives = "clone"\n[[lab.run]]\nid = "r"\nintent = "inspect"\n', "argv"),
    ('[[lab]]\nid = "a"\ntitle = "t"\narrives = "clone"\nfiels = {}\n[[lab.run]]\nid = "r"\nintent = "inspect"\nargv = ["true"]\n', "fiels"),
    ('[[lab]]\nid = "a"\ntitle = "t"\narrives = "clone"\n[[lab.run]]\nid = "r"\nintent = "inspect"\nargv = ["true"]\nexpect = "maybe"\n', "expect"),
    ('[[lab]]\nid = "a"\ntitle = "t"\narrives = "clone"\n[lab.files]\n"../escape" = "x"\n[[lab.run]]\nid = "r"\nintent = "inspect"\nargv = ["true"]\n', "escape"),
])
def test_bad_lab_files_are_rejected_with_the_offending_key(tmp_path, bad, msg):
    p = tmp_path / "bad.toml"
    p.write_text('[tool]\nid = "sh"\nname = "sh"\nversion = ["sh", "-c", "echo 1"]\n' + bad)
    with pytest.raises(LabError) as e:
        load_tool(str(p))
    assert msg in str(e.value)


@pytest.mark.skipif(not have_strace(), reason="needs strace")
def test_probe_reports_lookups_in_cwd_and_above(tmp_path):
    t = tool(tmp_path, BASE + """
        [[probe]]
        id = "cat"
        sh = "cat .hidden-config ../up.conf 2>/dev/null; true"
    """)
    r = run_probe(t, t["probe"][0], layout="outside")
    assert ".hidden-config" in r["cwd"]
    assert r["up"].get("up.conf") == [1]
    assert r["cwd"][".hidden-config"]["found"] is False


@pytest.mark.skipif(not have_strace(), reason="needs strace")
def test_probe_inside_home_reports_home_level(tmp_path):
    t = tool(tmp_path, BASE + """
        [[probe]]
        id = "true"
        argv = ["true"]
    """)
    r = run_probe(t, t["probe"][0], layout="inside")
    assert r["home_level"] == 3 and r["layout"] == "inside"


# ---- delivery: the fixture reaches the working directory the way the lab says it would


def test_clone_labs_are_delivered_through_a_real_git_clone(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "clone"
        title = "fixture arrives by git clone"
        arrives = "clone"
        [lab.files]
        "tool.sh" = { content = "#!/bin/sh\\n", mode = "755" }
        [[lab.run]]
        id = "look"
        intent = "inspect"
        sh = "test -d .git && test -x tool.sh && git status --porcelain | wc -l"
    """)
    assert r["delivery"] == "git clone"
    assert r["runs"][0]["output"].strip() == "0"      # clean checkout, nothing untracked


def test_clone_lab_fails_loudly_when_a_planted_file_cannot_survive_a_clone(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "myth"
        title = "hooks do not travel with a clone"
        arrives = "clone"
        [lab.files]
        ".git/hooks/post-checkout" = { content = "#!/bin/sh\\n{{CANARY}}\\n", mode = "755" }
        [[lab.run]]
        id = "status"
        intent = "inspect"
        argv = ["git", "status"]
    """)
    assert r["runs"][0]["status"] == "error"
    assert "does not survive" in r["runs"][0]["error"] and ".git/hooks/post-checkout" in r["runs"][0]["error"]


def test_archive_labs_keep_dot_git_contents(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "tar"
        title = "fixture arrives as an archive"
        arrives = "archive"
        setup = [["git", "init", "-q", "."]]
        [lab.files]
        ".git/config" = { append = "[inert]\\n\\tplanted = yes\\n" }
        [[lab.run]]
        id = "look"
        intent = "inspect"
        argv = ["git", "config", "inert.planted"]
    """)
    assert r["delivery"] == "tar"
    assert r["runs"][0]["output"].strip() == "yes"


def test_prepare_runs_after_delivery_and_before_the_measured_command(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "prep"
        title = "prepare step makes the file the run needs"
        arrives = "clone"
        prepare = [["sh", "-c", "test -d .git && echo '{{CANARY}}' > made.sh"]]
        [[lab.run]]
        id = "source"
        intent = "build"
        sh = ". ./made.sh"
        expect = "fires"
    """)
    assert r["runs"][0]["status"] == "ok"


def test_canary_firing_during_prepare_is_an_error_not_a_verdict(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "prepfire"
        title = "prepare itself runs the plant"
        arrives = "clone"
        prepare = [["sh", "./plant.sh"]]
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "true"
        intent = "inspect"
        argv = ["true"]
    """)
    assert r["runs"][0]["status"] == "error" and "prepare" in r["runs"][0]["error"]


def test_all_intents_are_accepted(tmp_path):
    t = tool(tmp_path, BASE + "".join("""
        [[lab]]
        id = "i-%s"
        title = "t"
        arrives = "ancestor"
        [[lab.run]]
        id = "r"
        intent = "%s"
        argv = ["true"]
    """ % (i, i) for i in ("inspect", "check", "sync", "build", "edit")))
    assert len(t["lab"]) == 5


# ---- environment: the caller's settings must not leak into a measurement


def test_isolated_runs_do_not_inherit_tool_settings_from_the_callers_environment(tmp_path, monkeypatch):
    monkeypatch.setenv("GIT_EDITOR", "true")
    monkeypatch.setenv("EDITOR", "true")
    monkeypatch.setenv("PAGER", "cat")
    monkeypatch.setenv("NPM_CONFIG_IGNORE_SCRIPTS", "true")
    monkeypatch.setenv("SOME_RANDOM_THING", "1")
    monkeypatch.setenv("HTTPS_PROXY", "http://127.0.0.1:9")
    monkeypatch.setenv("SSL_CERT_FILE", "/x/ca.crt")
    monkeypatch.setenv("JAVA_HOME", "/x/jdk")
    r = one(tmp_path, """
        [[lab]]
        id = "env"
        title = "what the command can see"
        arrives = "ancestor"
        [[lab.run]]
        id = "env"
        intent = "inspect"
        sh = "env | cut -d= -f1 | sort | tr '\\n' ' '"
    """)
    names = r["runs"][0]["output"].split()
    for leaked in ("GIT_EDITOR", "EDITOR", "PAGER", "NPM_CONFIG_IGNORE_SCRIPTS", "SOME_RANDOM_THING"):
        assert leaked not in names
    for kept in ("PATH", "HOME", "HTTPS_PROXY", "SSL_CERT_FILE", "JAVA_HOME", "TERM"):
        assert kept in names


def test_real_environment_is_passed_through_when_asked(tmp_path, monkeypatch):
    home = tmp_path / "myhome"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("SOME_RANDOM_THING", "1")
    t = tool(tmp_path, REVIEWED + """
        [[lab]]
        id = "env"
        title = "what the command can see"
        arrives = "ancestor"
        [[lab.run]]
        id = "env"
        intent = "inspect"
        sh = "echo thing=$SOME_RANDOM_THING; env | grep '^HOME='"
    """)
    r = run_lab(t, t["lab"][0], real_home=True)
    assert r["runs"][0]["output"].split() == ["thing=1", "HOME=" + str(home)]


def test_label_replaces_a_long_shell_line_in_the_recorded_command(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "label"
        title = "t"
        arrives = "ancestor"
        [[lab.run]]
        id = "r"
        intent = "inspect"
        label = "tool fetch"
        sh = "true; true; true"
    """)
    assert r["runs"][0]["command"] == "tool fetch"
    assert r["runs"][0]["exact"] == "true; true; true"


def test_background_processes_left_by_a_run_are_killed(tmp_path):
    import subprocess
    r = one(tmp_path, """
        [[lab]]
        id = "straggler"
        title = "command leaves a child running"
        arrives = "ancestor"
        [[lab.run]]
        id = "bg"
        intent = "inspect"
        sh = "sleep 31337.25 & echo started"
        timeout = 15
    """)
    assert r["runs"][0]["timed_out"] is False
    assert "started" in r["runs"][0]["output"]
    left = subprocess.run(["pgrep", "-f", "sleep 31337.25"], stdout=subprocess.PIPE).stdout.strip()
    assert left == b""


def test_pty_chunk_ending_in_a_control_character_is_typed_without_enter(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "raw"
        title = "a program reading keys one at a time"
        arrives = "ancestor"
        [[lab.run]]
        id = "keys"
        intent = "inspect"
        argv = ["python3", "-I", "-c", "import os, tty; tty.setraw(0); os.write(1, repr(os.read(0, 16)).encode())"]
        pty = true
        stdin = "ab\\t\\nnever-sent-because-the-program-exits\\n"
        timeout = 20
    """)
    assert "b'ab\\t'" in r["runs"][0]["output"]


def test_devnull_check_accepts_a_character_device_and_rejects_a_plain_file(tmp_path):
    from inert.labs import _is_char_device
    plain = tmp_path / "null"
    plain.write_text("")
    assert _is_char_device("/dev/null") is True
    assert _is_char_device(str(plain)) is False
    assert _is_char_device(str(tmp_path / "missing")) is False


def test_a_failed_match_is_reported_as_changed_even_when_the_verdict_agrees(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "gate-gone"
        title = "tool no longer prints its refusal"
        arrives = "ancestor"
        [[lab.run]]
        id = "refuse"
        intent = "inspect"
        sh = "echo 'something else entirely'"
        expect = "inert"
        match = "refusing to load"
    """)
    run = r["runs"][0]
    assert run["verdict"] == "inert" and run["matched"] is False
    assert run["status"] == "CHANGED"


def test_placeholders_are_expanded_in_stdin(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "stdin"
        title = "input that names the stage"
        arrives = "ancestor"
        [[lab.run]]
        id = "cat"
        intent = "inspect"
        argv = ["cat"]
        stdin = "home is {{HOME}}\\n"
    """)
    assert r["runs"][0]["output"] == "home is <stage>/home\n"


def test_displayed_commands_use_readable_quotes_and_named_placeholders(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "display"
        title = "t"
        arrives = "ancestor"
        [[lab.run]]
        id = "single-quotes"
        intent = "inspect"
        argv = ["echo", "require('./x').y"]
        [[lab.run]]
        id = "placeholders"
        intent = "inspect"
        argv = ["ls", "{{HOME}}/a b", "{{ROOT}}"]
        [[lab.run]]
        id = "plain"
        intent = "inspect"
        argv = ["echo", "it's", "$x"]
    """)
    shown = [x["command"] for x in r["runs"]]
    assert shown[0] == '''echo "require('./x').y"'''
    assert shown[1] == "ls '$HOME/a b' <dir>"
    assert shown[2] == """echo "it's" '$x'"""


def test_network_settings_of_the_measuring_machine_are_not_recorded(tmp_path, monkeypatch):
    monkeypatch.setenv("NO_PROXY", "localhost,internal-host.example.test,10.0.0.0/8")
    monkeypatch.setenv("HTTPS_PROXY", "http://proxy.example.test:3128")
    r = one(tmp_path, """
        [[lab]]
        id = "scrub"
        title = "a tool that prints its network configuration"
        arrives = "ancestor"
        [[lab.run]]
        id = "print"
        intent = "inspect"
        sh = "echo noproxy=$NO_PROXY; echo proxy=$HTTPS_PROXY; echo one=internal-host.example.test"
    """)
    out = r["runs"][0]["output"]
    assert "internal-host.example.test" not in out and "proxy.example.test" not in out
    assert "noproxy=" in out and "proxy=" in out


# ---- review fixes: no verdict without a completed command


def test_a_timeout_without_the_canary_is_an_error_not_inert(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "late"
        title = "the canary would run after the timeout"
        arrives = "ancestor"
        [[lab.run]]
        id = "slow"
        intent = "inspect"
        sh = "sleep 5; {{CANARY}}"
        timeout = 1
    """)
    run = r["runs"][0]
    assert run["status"] == "error" and "timed out" in run["error"]
    assert "verdict" not in run


def test_a_timeout_after_the_canary_ran_still_counts_as_fires(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "early"
        title = "the canary runs, then the command hangs"
        arrives = "ancestor"
        [[lab.run]]
        id = "hang"
        intent = "inspect"
        sh = "{{CANARY}}; sleep 30"
        timeout = 2
        expect = "fires"
    """)
    assert r["runs"][0]["verdict"] == "fires" and r["runs"][0]["status"] == "ok"


def test_a_command_that_could_not_start_is_an_error_not_inert(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "typo"
        title = "the shell cannot find the program"
        arrives = "ancestor"
        [[lab.run]]
        id = "missing"
        intent = "inspect"
        sh = "no-such-program-xyz --version"
    """)
    run = r["runs"][0]
    assert run["status"] == "error" and "127" in run["error"]


def test_pty_runs_also_wait_for_a_late_canary(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "async"
        title = "the canary is started in the background just before exit"
        arrives = "ancestor"
        [[lab.run]]
        id = "bg"
        intent = "inspect"
        sh = "trap '' HUP; (sleep 0.3; {{CANARY}}) >/dev/null 2>&1 &"
        pty = true
        linger = 1.5
    """)
    assert r["runs"][0]["verdict"] == "fires"


def test_pty_runs_have_a_controlling_terminal(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "ctty"
        title = "a program that opens /dev/tty"
        arrives = "ancestor"
        [[lab.run]]
        id = "tty"
        intent = "inspect"
        sh = "echo via-dev-tty > /dev/tty && echo opened"
        pty = true
    """)
    assert "opened" in r["runs"][0]["output"] and "via-dev-tty" in r["runs"][0]["output"]


def test_isolated_runs_do_not_inherit_tool_variables_that_merely_end_in_proxy(tmp_path, monkeypatch):
    monkeypatch.setenv("GOPROXY", "https://goproxy.example.test")
    monkeypatch.setenv("npm_config_https_proxy", "http://p.example.test:1")
    r = one(tmp_path, """
        [[lab]]
        id = "env2"
        title = "what the command can see"
        arrives = "ancestor"
        [[lab.run]]
        id = "env"
        intent = "inspect"
        sh = "env | cut -d= -f1 | sort | tr '\\n' ' '"
    """)
    names = r["runs"][0]["output"].split()
    assert "GOPROXY" not in names and "CARGO_HOME" not in names
    assert "npm_config_https_proxy" in names


def test_a_lab_with_no_firing_run_no_message_and_no_pairing_is_rejected(tmp_path):
    p = tmp_path / "bad.toml"
    p.write_text('[tool]\nid = "sh"\nname = "sh"\nversion = ["sh", "-c", "echo 1"]\n'
                 '[[lab]]\nid = "a"\ntitle = "t"\narrives = "clone"\n'
                 '[[lab.run]]\nid = "r"\nintent = "inspect"\nargv = ["true"]\nexpect = "inert"\n')
    with pytest.raises(LabError) as e:
        load_tool(str(p))
    assert "positive control" in str(e.value)


def test_pairing_with_a_sibling_lab_counts_as_a_control(tmp_path):
    t = tool(tmp_path, BASE + """
        [[lab]]
        id = "live"
        title = "the plant fires here"
        arrives = "ancestor"
        [lab.files]
        "p.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "r"
        intent = "build"
        sh = ". ./p.sh"
        expect = "fires"
        [[lab]]
        id = "quiet"
        title = "the same plant, a command that ignores it"
        arrives = "ancestor"
        paired_with = "live"
        [lab.files]
        "p.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "r"
        intent = "inspect"
        argv = ["true"]
        expect = "inert"
    """)
    assert [l["id"] for l in t["lab"]] == ["live", "quiet"]


def test_variables_a_run_sets_itself_are_shown_in_front_of_its_command(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "env-shown"
        title = "a run that sets a variable"
        arrives = "clone"
        [lab.env]
        LAB_WIDE = "1"
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "plain"
        intent = "build"
        argv = ["sh", "-c", ". ./plant.sh"]
        [[lab.run]]
        id = "with-env"
        intent = "inspect"
        argv = ["sh", "-c", "true"]
        env = { SWITCH = "off", WHERE = "{{HOME}}/x y", EMPTY = "" }
        [[lab.run]]
        id = "shell-line"
        intent = "inspect"
        sh = "cd . && true"
        env = { SWITCH = "off" }
        [[lab.run]]
        id = "labelled"
        intent = "inspect"
        argv = ["sh", "-c", "true"]
        env = { SWITCH = "off" }
        label = "sh, switched off"
    """)
    shown = {run["id"]: run["command"] for run in r["runs"]}
    assert shown["plain"] == "LAB_WIDE=1 sh -c '. ./plant.sh'"       # the lab's own variable is part of the row
    assert shown["with-env"] == "LAB_WIDE=1 SWITCH=off WHERE='$HOME/x y' EMPTY= sh -c true"
    assert shown["shell-line"] == "cd . && true   (with LAB_WIDE=1 SWITCH=off)"
    assert shown["labelled"] == "sh, switched off"


def test_variables_set_for_a_whole_tool_are_not_repeated_on_every_row(tmp_path):
    t = tool(tmp_path, BASE.replace('name = "POSIX shell"', 'name = "POSIX shell"\n    env = { CACHE = "{{HOME}}/c" }') + """
        [[lab]]
        id = "tool-env"
        title = "t"
        arrives = "ancestor"
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "plain"
        intent = "build"
        argv = ["sh", "-c", ". ./plant.sh"]
    """)
    r = run_lab(t, t["lab"][0])
    assert r["runs"][0]["command"] == "sh -c '. ./plant.sh'"


@pytest.mark.skipif(not have_strace(), reason="needs strace")
def test_variables_a_probe_sets_itself_are_shown_in_front_of_its_command(tmp_path):
    t = tool(tmp_path, BASE + """
        [[probe]]
        id = "with-env"
        argv = ["sh", "-c", "true"]
        env = { SWITCH = "off" }
    """)
    r = run_probe(t, t["probe"][0], layout="outside")
    assert r["command"] == "SWITCH=off sh -c true"


# -- runs that change the user's own files, and the real home directory ------

@pytest.mark.parametrize("run, lab, expected", [
    ({"argv": ["git", "status"]}, {}, False),
    ({"argv": ["coverage", "report", "--rcfile={{HOME}}/empty.rc"]}, {}, False),      # the stage's own empty HOME
    ({"sh": "git config --global safe.bareRepository explicit; __git_ps1"}, {}, True),
    ({"argv": ["composer", "config", "--global", "use-parent-dir", "false"]}, {}, True),
    ({"sh": 'echo x > "$HOME/tool.js" && node "$HOME/tool.js"'}, {}, True),
    ({"sh": "echo x > ${HOME}/a"}, {}, True),
    ({"sh": "cd ~ && tool"}, {}, True),
    ({"sh": "tool --config ~/x.toml"}, {}, True),
    ({"argv": ["ls", "{{REAL_HOME}}/.cache"]}, {}, True),
    ({"argv": ["npm", "config", "set", "ignore-scripts", "true"]}, {}, True),
    ({"argv": ["pip", "install", "--user", "."]}, {}, True),
    ({"argv": ["true"], "stdin": "git config --global a.b c\n"}, {}, True),
    ({"argv": ["true"]}, {"prepare": [["sh", "-c", 'echo a > "$HOME/.npmrc"']]}, True),
    ({"argv": ["true"]}, {"setup": [["git", "config", "--global", "a.b", "c"]]}, True),
    ({"argv": ["true"], "empty_home_only": True}, {}, True),
    ({"argv": ["grep", "-r", "a~b", "."]}, {}, False),                                # a tilde inside a word is not HOME
])
def test_commands_that_would_change_the_users_own_files_are_recognised(run, lab, expected):
    from inert.labs import touches_user_state
    assert touches_user_state(run, lab) is expected


REAL_HOME_LAB = """
    [[lab]]
    id = "real"
    title = "runs that must not reach a real home directory"
    arrives = "ancestor"
    [lab.files]
    "plant.sh" = "{{CANARY}}\\n"
    [[lab.run]]
    id = "writes-home"
    intent = "inspect"
    sh = 'echo clobbered > "$HOME/precious"'
    [[lab.run]]
    id = "looks"
    intent = "inspect"
    sh = ". ./plant.sh"
    [[lab.run]]
    id = "installs"
    intent = "sync"
    sh = "echo installed > installed.txt; . ./plant.sh"
"""


def test_with_the_real_home_a_run_that_writes_there_is_skipped_and_installs_are_left_out(tmp_path, monkeypatch):
    home = tmp_path / "myhome"
    home.mkdir()
    (home / "precious").write_text("mine\n")
    monkeypatch.setenv("HOME", str(home))
    t = tool(tmp_path, REVIEWED + REAL_HOME_LAB)
    r = run_lab(t, t["lab"][0], real_home=True)
    by_id = {run["id"]: run for run in r["runs"]}
    assert set(by_id) == {"writes-home", "looks"}                 # the sync run is not run at all
    assert by_id["writes-home"]["status"] == "skipped"
    assert "home directory" in by_id["writes-home"]["skip_reason"]
    assert by_id["writes-home"]["needs_empty_home"] is True
    assert by_id["looks"]["verdict"] == "fires"
    assert (home / "precious").read_text() == "mine\n"


def test_with_an_empty_home_the_same_runs_all_run(tmp_path):
    t = tool(tmp_path, BASE + REAL_HOME_LAB)
    r = run_lab(t, t["lab"][0])
    assert [run.get("verdict") for run in r["runs"]] == ["inert", "fires", "fires"]


def test_with_the_real_home_a_lab_whose_preparation_writes_there_is_skipped_whole(tmp_path, monkeypatch):
    home = tmp_path / "myhome"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    t = tool(tmp_path, REVIEWED + """
        [[lab]]
        id = "prep"
        title = "preparation writes a user-level config file"
        arrives = "ancestor"
        prepare = [["sh", "-c", 'echo setting > "$HOME/.toolrc"']]
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "looks"
        intent = "inspect"
        sh = ". ./plant.sh"
    """)
    r = run_lab(t, t["lab"][0], real_home=True)
    assert [run["status"] for run in r["runs"]] == ["skipped"]
    assert not (home / ".toolrc").exists()


def test_runs_can_be_limited_to_some_intents(tmp_path):
    t = tool(tmp_path, BASE + REAL_HOME_LAB)
    r = run_lab(t, t["lab"][0], intents=("inspect", "check"))
    assert [run["id"] for run in r["runs"]] == ["writes-home", "looks"]


def test_files_a_command_leaves_in_the_empty_home_are_recorded(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "home-writes"
        title = "a tool that keeps a cache and a history file"
        arrives = "ancestor"
        prepare = [["sh", "-c", 'echo before > "$HOME/.made-by-prepare"']]
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "writes"
        intent = "build"
        sh = 'mkdir -p "$HOME/.cache/tool/a/b" && echo x > "$HOME/.cache/tool/a/b/f" && echo y > "$HOME/.tool_history"; . ./plant.sh'
        [[lab.run]]
        id = "clean"
        intent = "inspect"
        argv = ["true"]
    """)
    writes, clean = r["runs"]
    assert writes["home_writes"] == [".cache/tool/a/…", ".tool_history"]
    assert "home_writes" not in clean


def test_with_the_real_home_the_fixture_is_still_built_with_an_empty_one(tmp_path, monkeypatch):
    home = tmp_path / "myhome"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("SOME_RANDOM_THING", "1")
    t = tool(tmp_path, REVIEWED + """
        [[lab]]
        id = "building"
        title = "what setup, preparation and the measured command each see"
        arrives = "ancestor"
        setup = [["sh", "-c", "env | grep -E '^(HOME|SOME_RANDOM_THING)=' > seen-by-setup; true"]]
        prepare = [["sh", "-c", "env | grep -E '^(HOME|SOME_RANDOM_THING)=' > seen-by-prepare; true"]]
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "look"
        intent = "inspect"
        sh = "cat seen-by-setup seen-by-prepare; echo --; env | grep -E '^(HOME|SOME_RANDOM_THING)=' | sort; . ./plant.sh"
    """)
    r = run_lab(t, t["lab"][0], real_home=True)
    before, measured = r["runs"][0]["output"].split("--")
    assert str(home) not in before and "SOME_RANDOM_THING" not in before
    assert before.count("HOME=") == 2
    assert measured.split() == ["HOME=" + str(home), "SOME_RANDOM_THING=1"]


def test_with_the_real_home_variables_that_point_a_tool_somewhere_else_are_dropped(tmp_path, monkeypatch):
    home = tmp_path / "myhome"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "CDPATH"):
        monkeypatch.setenv(name, str(tmp_path / "elsewhere"))
    monkeypatch.setenv("GIT_PAGER", "cat")
    t = tool(tmp_path, REVIEWED + """
        [[lab]]
        id = "env"
        title = "what the measured command can see"
        arrives = "ancestor"
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "look"
        intent = "inspect"
        sh = "env | grep -E '^(GIT_|CDPATH)' | sort; . ./plant.sh"
    """)
    r = run_lab(t, t["lab"][0], real_home=True)
    seen = {line.split("=", 1)[0] for line in r["runs"][0]["output"].split()}
    assert "GIT_PAGER" in seen                                   # an ordinary setting of the caller's is passed
    assert not seen & {"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "CDPATH"}


def test_with_the_real_home_a_tool_that_was_not_reviewed_for_it_is_left_out(tmp_path, monkeypatch):
    home = tmp_path / "myhome"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    t = tool(tmp_path, BASE + """
        [[lab]]
        id = "unreviewed"
        title = "t"
        arrives = "ancestor"
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "look"
        intent = "inspect"
        sh = "echo ran > ran.txt; . ./plant.sh"
    """)
    r = run_lab(t, t["lab"][0], real_home=True)
    (run,) = r["runs"]
    assert run["status"] == "skipped" and run["needs_empty_home"] is True
    assert "not been reviewed" in run["skip_reason"]


@pytest.mark.parametrize("run, lab", [
    ({"argv": ["npm", "install", "-g", "x"]}, {}),
    ({"argv": ["go", "env", "-w", "GOFLAGS=-mod=mod"]}, {}),
    ({"sh": "direnv allow . && direnv export bash"}, {}),
    ({"sh": "tool --config $XDG_CONFIG_HOME/tool.toml"}, {}),
    ({"sh": "cat ~someone/.profile"}, {}),
    ({"argv": ["tool"], "env": {"CACHE": "{{REAL_HOME}}/.cache/tool"}}, {}),
    ({"argv": ["tool"]}, {"env": {"CACHE": "{{REAL_HOME}}/.cache/tool"}}),
])
def test_more_ways_of_reaching_user_level_state_are_recognised(run, lab):
    from inert.labs import touches_user_state
    assert touches_user_state(run, lab) is True


def test_a_pairing_must_name_a_lab_in_which_something_is_expected_to_fire(tmp_path):
    body = BASE + """
        [[lab]]
        id = "a"
        title = "all inert, paired with b"
        arrives = "ancestor"
        paired_with = "b"
        [[lab.run]]
        id = "x"
        intent = "inspect"
        argv = ["true"]
        expect = "inert"
        [[lab]]
        id = "b"
        title = "also all inert"
        arrives = "ancestor"
        [[lab.run]]
        id = "x"
        intent = "inspect"
        argv = ["true"]
        expect = "inert"
        match = "something"
    """
    with pytest.raises(LabError, match="paired_with"):
        tool(tmp_path, body)


def test_an_empty_match_is_not_a_positive_control(tmp_path):
    with pytest.raises(LabError, match="match"):
        tool(tmp_path, BASE + """
            [[lab]]
            id = "a"
            title = "all inert, asserting nothing"
            arrives = "ancestor"
            [[lab.run]]
            id = "x"
            intent = "inspect"
            argv = ["true"]
            expect = "inert"
            match = ""
        """)


def test_the_version_of_a_tool_is_read_without_the_callers_settings(tmp_path, monkeypatch):
    from inert.labs import tool_version
    home = tmp_path / "myhome"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("SOME_RANDOM_THING", "1")
    t = tool(tmp_path, BASE.replace('"echo sh-test 1.0"', "\"echo v1 thing=${SOME_RANDOM_THING:-unset} cwd=$(ls -A | wc -l); env | grep -c '^HOME=%s$'\"" % home))
    assert tool_version(t) == "v1 thing=unset cwd=0"


def test_with_the_real_home_a_run_on_a_terminal_is_left_out(tmp_path, monkeypatch):
    # On a terminal the caller's own pager, editor or line editor takes part,
    # and those keep history files in the home directory.
    home = tmp_path / "myhome"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    t = tool(tmp_path, REVIEWED + """
        [[lab]]
        id = "terminal"
        title = "t"
        arrives = "ancestor"
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "on-a-terminal"
        intent = "inspect"
        sh = ". ./plant.sh"
        pty = true
        [[lab.run]]
        id = "on-pipes"
        intent = "inspect"
        sh = ". ./plant.sh"
    """)
    r = run_lab(t, t["lab"][0], real_home=True)
    by_id = {run["id"]: run for run in r["runs"]}
    assert by_id["on-a-terminal"]["status"] == "skipped" and by_id["on-a-terminal"]["needs_empty_home"] is True
    assert "terminal" in by_id["on-a-terminal"]["skip_reason"]
    assert by_id["on-pipes"]["verdict"] == "fires"


@pytest.mark.parametrize("files", [
    {"link": {"symlink": "{{REAL_HOME}}/Documents"}},
    {"conf": "include {{REAL_HOME}}/.toolrc\n"},
    {"conf": {"content": "x", "append": "path={{REAL_HOME}}\n"}},
])
def test_a_planted_file_that_names_the_real_home_keeps_its_lab_away_from_one(files):
    from inert.labs import touches_user_state
    assert touches_user_state({"argv": ["true"]}, {"files": files}) is True
    assert touches_user_state({"argv": ["true"]}, {"files": {"conf": "path=$HOME/x ~/y\n"}}) is False   # only data


def test_a_run_that_needs_root_is_skipped_for_anyone_else(tmp_path, monkeypatch):
    body = BASE + """
        [[lab]]
        id = "owner"
        title = "t"
        arrives = "ancestor"
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "chown"
        intent = "inspect"
        sh = ". ./plant.sh"
        requires_root = true
    """
    import os
    monkeypatch.setattr(os, "geteuid", lambda: 1000)
    t = tool(tmp_path, body)
    (run,) = run_lab(t, t["lab"][0])["runs"]
    assert run["status"] == "skipped" and run["skip_reason"] == "needs root"


def test_set_up_steps_do_not_read_system_wide_git_configuration_but_measured_commands_do(tmp_path):
    r = one(tmp_path, """
        [[lab]]
        id = "nosystem"
        title = "t"
        arrives = "ancestor"
        setup = [["sh", "-c", "env | grep -c '^GIT_CONFIG_NOSYSTEM=1$' > seen-by-setup; true"]]
        prepare = [["sh", "-c", "env | grep -c '^GIT_CONFIG_NOSYSTEM=1$' > seen-by-prepare; true"]]
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "look"
        intent = "build"
        sh = "cat seen-by-setup seen-by-prepare; env | grep -c '^GIT_CONFIG_NOSYSTEM'; . ./plant.sh"
    """)
    assert r["runs"][0]["output"].split() == ["1", "1", "0"]


def test_isolated_runs_do_not_inherit_the_callers_language(tmp_path, monkeypatch):
    # Messages are matched in English, so a run must not print them in the caller's language.
    monkeypatch.setenv("LANG", "de_DE.UTF-8")
    monkeypatch.setenv("LANGUAGE", "de:fr")
    monkeypatch.setenv("LC_MESSAGES", "de_DE.UTF-8")
    monkeypatch.setenv("LC_ALL", "de_DE.UTF-8")
    r = one(tmp_path, """
        [[lab]]
        id = "locale"
        title = "t"
        arrives = "ancestor"
        [lab.files]
        "plant.sh" = "{{CANARY}}\\n"
        [[lab.run]]
        id = "look"
        intent = "build"
        sh = "env | grep -E '^(LANG|LANGUAGE|LC_[A-Z]+)=' | sort; . ./plant.sh"
    """)
    assert r["runs"][0]["output"].split() == ["LANG=C.UTF-8"]


@pytest.mark.skipif(not have_strace(), reason="needs strace")
def test_placeholders_are_expanded_in_what_is_typed_to_a_probe(tmp_path):
    t = tool(tmp_path, BASE + """
        [[probe]]
        id = "typed"
        sh = "read f; cat \\"$f\\" 2>/dev/null; true"
        stdin = "{{CWD}}/named-in-stdin\\n"
    """)
    r = run_probe(t, t["probe"][0], layout="outside")
    assert "named-in-stdin" in r["cwd"]
