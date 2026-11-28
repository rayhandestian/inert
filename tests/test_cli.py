"""The command line, exercised through main()."""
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
