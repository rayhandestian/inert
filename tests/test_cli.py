"""The command line, exercised through main()."""
import os
import textwrap

from inert.cli import main

LAB = """
    [tool]
    id = "sh"
    name = "POSIX shell"
    version = ["sh", "-c", "echo sh 1.0"]

    [[lab]]
    id = "source"
    title = "a planted script"
    arrives = "ancestor"
    [lab.files]
    "plant.sh" = "{{CANARY}}\\n"

    [[lab.run]]
    id = "look"
    intent = "inspect"
    sh = ". ./plant.sh"
    label = "look at it"
    expect = "fires"

    [[lab.run]]
    id = "ignore"
    intent = "inspect"
    argv = ["true"]
    expect = "fires"

    [[lab.run]]
    id = "build"
    intent = "build"
    sh = ". ./plant.sh"
    expect = "fires"

    [[lab.run]]
    id = "safe"
    intent = "inspect"
    argv = ["true"]
    expect = "inert"
    recipe = "do nothing"
"""


def write(tmp_path):
    p = tmp_path / "sh.toml"
    p.write_text(textwrap.dedent(LAB))
    return str(p)


def test_audit_lists_looking_commands_that_fire_and_differences_from_the_reference(tmp_path, capsys):
    code = main(["audit", write(tmp_path), "--home", "isolated"])
    out = capsys.readouterr().out
    assert "look at it" in out                       # an inspect run that fired here
    assert "differs from the reference" in out       # 'ignore' was expected to fire and did not
    assert "true" in out
    assert code == 1                                 # something differs
    assert ". ./plant.sh" not in out.split("differs from the reference")[0].split("look at it")[1].split("\n")[0]


def test_audit_does_not_list_build_commands_in_the_looking_section(tmp_path, capsys):
    main(["audit", write(tmp_path), "--home", "isolated"])
    out = capsys.readouterr().out
    section = out.split("ran the canary")[1].split("differs from the reference")[0]
    assert "look at it" in section and "build" not in section


def test_check_exits_zero_on_a_valid_file(tmp_path, capsys):
    assert main(["check", write(tmp_path)]) == 0
    assert "1 file(s) valid" in capsys.readouterr().out


def test_run_records_the_tool_notes_with_the_results(tmp_path, capsys):
    import json
    p = tmp_path / "sh.toml"
    p.write_text(textwrap.dedent(LAB).replace(
        'name = "POSIX shell"', 'name = "POSIX shell"\nnotes = "Installed as /bin/sh. Runs keep HOME empty."'))
    out = tmp_path / "res"
    main(["run", str(p), "--out", str(out), "--no-probes"])
    capsys.readouterr()
    saved = json.loads((out / "sh.json").read_text())
    assert saved["notes"] == "Installed as /bin/sh. Runs keep HOME empty."


def test_audit_runs_only_looking_and_checking_commands_and_defaults_to_an_empty_home(tmp_path, capsys):
    main(["audit", write(tmp_path)])
    out = capsys.readouterr().out
    assert "3 looking and checking runs measured with an empty HOME" in out      # the build run is not run


def test_audit_with_the_real_home_leaves_out_runs_that_would_write_there(tmp_path, capsys, monkeypatch):
    home = tmp_path / "myhome"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    p = tmp_path / "sh.toml"
    p.write_text(textwrap.dedent(LAB).replace('name = "POSIX shell"', 'name = "POSIX shell"\nreal_home_ok = true')
                 + textwrap.dedent("""
        [[lab.run]]
        id = "writes-home"
        intent = "inspect"
        sh = 'echo x > "$HOME/written"'
        expect = "inert"
    """))
    main(["audit", str(p), "--home", "real"])
    out = capsys.readouterr().out
    assert "3 looking and checking runs measured with your environment and HOME" in out
    assert "1 run left out" in out and "home directory" in out
    assert not (home / "written").exists()


def test_results_for_publication_cannot_be_recorded_with_a_real_home(tmp_path):
    import pytest
    with pytest.raises(SystemExit):
        main(["run", write(tmp_path), "--out", str(tmp_path / "res"), "--home", "real"])


def test_audit_with_the_real_home_says_which_tools_it_did_not_run_at_all(tmp_path, capsys, monkeypatch):
    home = tmp_path / "myhome"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    main(["audit", write(tmp_path), "--home", "real"])          # LAB is not marked real_home_ok
    out = capsys.readouterr().out
    assert "0 looking and checking runs measured" in out
    assert "Not reviewed for use with a real home directory, so not run: POSIX shell." in out


def test_check_does_not_call_a_lab_with_a_message_to_match_uncontrolled(tmp_path, capsys):
    p = tmp_path / "sh.toml"
    p.write_text(textwrap.dedent("""
        [tool]
        id = "sh"
        name = "POSIX shell"
        version = ["sh", "-c", "echo sh 1.0"]
        [[lab]]
        id = "refusal"
        title = "a tool that says no"
        arrives = "ancestor"
        [[lab.run]]
        id = "ask"
        intent = "inspect"
        sh = "echo refused"
        expect = "inert"
        match = "refused"
    """))
    assert main(["check", str(p)]) == 0
    assert "no positive control" not in capsys.readouterr().out


def test_a_kept_stage_directory_is_named_in_the_output(tmp_path, capsys):
    import re, shutil
    main(["lab", write(tmp_path), "--lab", "source", "--run", "look", "--keep"])
    out = capsys.readouterr().out
    m = re.search(r"kept: (\S+)", out)
    assert m and os.path.isdir(m.group(1))
    shutil.rmtree(m.group(1))


def test_run_records_what_every_run_of_a_tool_or_lab_was_given(tmp_path, capsys):
    import json
    p = tmp_path / "sh.toml"
    p.write_text(textwrap.dedent(LAB)
                 .replace('name = "POSIX shell"', 'name = "POSIX shell"\nenv = { CACHE = "{{HOME}}/cache" }')
                 .replace('arrives = "ancestor"', 'arrives = "ancestor"\nnotes = "Run as root."\nenv = { SWITCH = "on" }'))
    out = tmp_path / "res"
    main(["run", str(p), "--out", str(out), "--no-probes"])
    capsys.readouterr()
    saved = json.loads((out / "sh.json").read_text())
    assert saved["env"] == {"CACHE": "$HOME/cache"}
    assert saved["labs"][0]["notes"] == "Run as root."
    assert saved["labs"][0]["env"] == {"SWITCH": "on"}


def test_anyone_without_a_sandbox_is_told_so(tmp_path, capsys, monkeypatch):
    from inert import sandbox
    monkeypatch.setattr(sandbox, "active", lambda: False)
    monkeypatch.setattr(os, "geteuid", lambda: 1000)
    main(["lab", write(tmp_path), "--lab", "source", "--run", "safe"])
    assert "no sandbox" in capsys.readouterr().err


def test_audit_calls_a_run_without_a_verdict_what_it_is(tmp_path, capsys):
    p = tmp_path / "sh.toml"
    p.write_text(textwrap.dedent(LAB) + textwrap.dedent("""
        [[lab.run]]
        id = "slow"
        intent = "inspect"
        argv = ["sleep", "5"]
        timeout = 1
        expect = "inert"
    """))
    main(["audit", str(p)])
    out = capsys.readouterr().out
    assert "no verdict" in out and "could not be set up" not in out
