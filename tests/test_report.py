"""The report: flattening results and choosing what goes in which table."""
import json

from inert.report import code, collect, fired, recipes, write_report


def make_results(tmp_path):
    d = tmp_path / "res"
    d.mkdir()
    (d / "host.json").write_text(json.dumps({"when": "2026-11-28T00:00:00Z", "os": "TestOS", "python": "3.13"}))
    (d / "git.json").write_text(json.dumps({
        "tool": {"id": "git", "name": "Git"}, "version": "git version 2.43.0", "docs": "https://example.invalid/git",
        "probes": [
            {"id": "status", "layout": "outside", "status": "ok", "command": "git status", "lists_cwd": False,
             "cwd": {".git": {"found": False, "calls": ["newfstatat"]}}, "up": {".git": [1, 2, 3, 4, 5, 6]},
             "reaches_root": [".git"], "home": {}, "home_level": None, "exec_in_tree": [], "programs": []},
            {"id": "status", "layout": "inside", "status": "ok", "command": "git status", "lists_cwd": False,
             "cwd": {".git": {"found": False, "calls": ["newfstatat"]}}, "up": {".git": [1, 2, 3, 4, 5, 6]},
             "reaches_root": [".git"], "home": {}, "home_level": 3, "exec_in_tree": [], "programs": []},
        ],
        "labs": [
            {"id": "fsmonitor", "title": "core.fsmonitor in .git/config", "arrives": "archive", "delivery": "tar",
             "plants": [".git/config"],
             "why": "Git runs it.", "docs": ["https://example.invalid/fsmonitor"],
             "runs": [
                 {"id": "status", "intent": "inspect", "command": "git status", "verdict": "fires", "expect": "fires", "status": "ok"},
                 {"id": "log", "intent": "inspect", "command": "git log -1", "verdict": "inert", "expect": "inert", "status": "ok"},
                 {"id": "add", "intent": "edit", "command": "git add -A", "verdict": "fires", "expect": "fires", "status": "ok"},
                 {"id": "override", "intent": "inspect", "command": "git -c core.fsmonitor=false status", "verdict": "inert",
                  "expect": "inert", "status": "ok", "recipe": "override the key"},
                 {"id": "bad", "intent": "inspect", "command": "git --no-pager status", "verdict": "fires",
                  "expect": "fires", "status": "ok", "recipe": "--no-pager"},
                 {"id": "ctl", "intent": "inspect", "command": "git status", "verdict": "fires", "expect": "fires",
                  "status": "ok", "note": "control: the plant is live"},
                 {"id": "gone", "intent": "inspect", "command": "git missing", "status": "skipped", "skip_reason": "x not found"},
             ]},
            {"id": "embedded", "title": "embedded | bare `repo`", "arrives": "clone", "delivery": "git clone",
             "plants": ["vendor/lib/config", "vendor/lib/HEAD"],
             "why": "", "docs": [],
             "runs": [{"id": "status", "intent": "inspect", "command": "git status", "verdict": "fires", "expect": "inert", "status": "CHANGED"}]},
        ]}))
    return d


def test_collect_flattens_every_run_with_its_tool_and_lab(tmp_path):
    rows = collect(str(make_results(tmp_path)))["rows"]
    assert len(rows) == 8
    r = rows[0]
    assert (r["tool"], r["lab"], r["run"], r["arrives"], r["verdict"]) == ("git", "fsmonitor", "status", "archive", "fires")
    assert r["title"] == "core.fsmonitor in .git/config" and r["tool_name"] == "Git"


def test_fired_lists_non_recipe_runs_of_one_intent_clone_first(tmp_path):
    rows = collect(str(make_results(tmp_path)))["rows"]
    got = [(r["lab"], r["run"]) for r in fired(rows, "inspect")]
    assert got == [("embedded", "status"), ("fsmonitor", "status")]     # clone before archive; recipes, controls and skips excluded
    assert [(r["lab"], r["run"]) for r in fired(rows, "edit")] == [("fsmonitor", "add")]


def test_recipes_are_split_into_held_and_failed(tmp_path):
    rows = collect(str(make_results(tmp_path)))["rows"]
    held, failed = recipes(rows)
    assert [r["run"] for r in held] == ["override"]
    assert [r["run"] for r in failed] == ["bad"]


def test_code_escapes_pipes_and_backticks_for_a_table_cell():
    assert code("a | b") == "`a \\| b`"
    assert code("say `hi`") == "`` say `hi` ``"


def test_write_report_produces_summary_and_a_page_per_tool(tmp_path):
    out = tmp_path / "out"
    write_report(str(make_results(tmp_path)), str(out))
    summary = (out / "README.md").read_text()
    assert "git version 2.43.0" in summary
    assert "`git status`" in summary and "embedded \\| bare" in summary
    assert "CHANGED" in summary or "differs from the recorded expectation" in summary
    page = (out / "git.md").read_text()
    assert "core.fsmonitor in .git/config" in page and "`git log -1`" in page
    assert ".git" in page and "to `/`" in page
    flat = json.loads((out / "runs.json").read_text())
    assert len(flat) == 8


def test_watchlist_names_the_planted_paths_of_labs_where_something_fired(tmp_path):
    from inert.report import watchlist
    data = collect(str(make_results(tmp_path)))
    wl = watchlist(data)
    paths = {(w["tool"], w["path"]) for w in wl}
    assert ("git", ".git/config") in paths and ("git", "vendor/lib/config") in paths
    entry = next(w for w in wl if w["path"] == ".git/config")
    assert entry["arrives"] == "archive"
    assert "git status" in entry["fired_for"] and "git add -A" in entry["fired_for"]
    assert "git log -1" not in entry["fired_for"]


def test_write_report_writes_the_watchlist(tmp_path):
    out = tmp_path / "out"
    write_report(str(make_results(tmp_path)), str(out))
    wl = json.loads((out / "watchlist.json").read_text())
    assert any(w["path"] == ".git/config" for w in wl)
    assert "`.git/config`" in (out / "WATCHLIST.md").read_text()


# ---- review fixes


def _probe(up, cwd=(".x",), home_level=None, levels=6, command="tool"):
    return {"id": "p", "layout": "inside" if home_level else "outside", "status": "ok", "command": command,
            "lists_cwd": False, "lists_up": [], "cwd": {n: {"found": False, "calls": ["openat"]} for n in cwd},
            "up": up, "reaches_root": [n for n, lv in up.items() if levels in lv], "home": {},
            "home_level": home_level, "levels": levels, "exec_in_tree": [], "programs": []}


def _reach(probe):
    from inert.report import _probe_summary
    return {k: v["reach"] for k, v in _probe_summary({"probes": [probe]}).items()}


def test_up_to_the_root_needs_every_level_without_a_gap():
    assert _reach(_probe({".x": [1, 2, 3, 4, 5, 6]})) == {".x": "root"}
    assert _reach(_probe({".x": [6]})) == {".x": "root-only"}
    assert _reach(_probe({".x": [1, 2]})) == {".x": "levels"}
    assert _reach(_probe({})) == {".x": "here"}


def test_reading_the_same_name_in_home_is_not_an_upward_search():
    assert _reach(_probe({".x": [3]}, home_level=3)) == {".x": "home-only"}
    assert _reach(_probe({".x": [1, 2, 3]}, home_level=3)) == {".x": "home"}


def test_a_file_looked_for_only_in_home_is_not_listed():
    assert _reach(_probe({".toolrc": [3]}, cwd=(), home_level=3)) == {}


def test_a_mitigation_only_counts_as_held_where_something_fires_without_it(tmp_path):
    from inert.report import recipes_untested
    d = make_results(tmp_path)
    doc = json.loads((d / "git.json").read_text())
    doc["labs"].append({"id": "quiet", "title": "nothing fires here", "arrives": "clone", "delivery": "git clone",
                        "plants": [], "why": "", "docs": [],
                        "runs": [{"id": "plain", "intent": "inspect", "command": "git x", "verdict": "inert",
                                  "expect": "inert", "status": "ok"},
                                 {"id": "switch", "intent": "inspect", "command": "git --safe x", "verdict": "inert",
                                  "expect": "inert", "status": "ok", "recipe": "--safe"}]})
    (d / "git.json").write_text(json.dumps(doc))
    rows = collect(str(d))["rows"]
    held, failed = recipes(rows)
    assert [r["run"] for r in held] == ["override"]
    assert [r["run"] for r in recipes_untested(rows)] == ["switch"]


def test_headline_counts_ordinary_runs_separately_from_controls_and_mitigations(tmp_path):
    from inert.report import headline
    h = headline(collect(str(make_results(tmp_path))))
    # ordinary: fsmonitor status/log/add + embedded status; control and two mitigation runs are not ordinary
    assert (h["plain"], h["plain_fired"], h["controls"]) == (4, 3, 1)
    assert (h["look"], h["look_fired"], h["look_clone"]) == (3, 2, 1)
    assert (h["mitigations"], h["held"], h["failed"]) == (2, 1, 1)
    assert h["tools"] == 1 and h["tools_with_labs"] == 1 and h["root_tools"] == 1


def test_a_tool_page_says_how_the_tool_was_set_up_when_the_results_carry_notes(tmp_path):
    d = make_results(tmp_path)
    doc = json.loads((d / "git.json").read_text())
    doc["notes"] = "Ubuntu package. Every run has GIT_CONFIG_NOSYSTEM=1 | and an empty HOME."
    (d / "git.json").write_text(json.dumps(doc))
    out = tmp_path / "out"
    write_report(str(d), str(out))
    page = (out / "git.md").read_text()
    assert "## How it was set up" in page
    assert "Ubuntu package. Every run has GIT_CONFIG_NOSYSTEM=1 | and an empty HOME." in page
    assert page.index("## How it was set up") < page.index("## Labs")


def test_a_tool_page_without_notes_has_no_empty_section(tmp_path):
    out = tmp_path / "out"
    write_report(str(make_results(tmp_path)), str(out))
    assert "How it was set up" not in (out / "git.md").read_text()


def test_marked_spans_in_a_document_are_filled_and_everything_else_is_left_alone():
    from inert.report import fill_numbers
    text = "Intro.\n<!--n:A-->old words<!--/n--> in a\nparagraph, and <!--n:B-->5<!--/n--> more.\n"
    assert fill_numbers(text, {"A": "new words", "B": "7"}) == (
        "Intro.\n<!--n:A-->new words<!--/n--> in a\nparagraph, and <!--n:B-->7<!--/n--> more.\n")


def test_a_marked_span_with_no_value_is_an_error_not_a_silent_gap():
    import pytest
    from inert.report import fill_numbers
    with pytest.raises(KeyError):
        fill_numbers("<!--n:MISSING-->x<!--/n-->", {"A": "1"})


def test_document_numbers_include_the_recorded_audit_when_there_is_one(tmp_path):
    from inert.report import document_numbers
    d = make_results(tmp_path)
    assert "AUDIT_COUNT" not in document_numbers(str(d))
    (d / "audit-git.txt").write_text("x\nWhere this machine differs from the reference verdicts (4):\n  a\n")
    values = document_numbers(str(d))
    assert values["AUDIT_COUNT"] == "4"
    assert values["NUMBERS_INTRO"].startswith("1 tools, 2 labs")


def test_the_mitigation_tables_have_anchors_that_do_not_change_with_the_counts(tmp_path):
    out = tmp_path / "out"
    write_report(str(make_results(tmp_path)), str(out))
    summary = (out / "README.md").read_text()
    assert '<a id="mitigations-that-held"></a>' in summary
    assert '<a id="mitigations-that-did-not-hold"></a>' in summary


def test_headline_counts_traced_tools_and_switches_with_nothing_to_stop(tmp_path):
    from inert.report import headline
    h = headline(collect(str(make_results(tmp_path))))
    assert h["traced"] == 1 and h["root_tools"] == 1
    assert h["mitigation_runs"] == h["held"] + h["failed"] + h["nothing_to_stop"]


def test_the_readme_sentences_say_what_is_and_is_not_counted():
    from inert.report import readme_sentences
    s = readme_sentences({"tools": 49, "tools_with_labs": 45, "labs": 196, "runs": 1171, "look": 600, "look_fired": 250,
                          "look_clone": 188, "check": 99, "check_fired": 74, "tools_clone": 33, "traced": 47,
                          "root_tools": 33, "mitigation_runs": 226, "held": 187, "failed": 38, "nothing_to_stop": 1})
    assert "33 of the 47 tools that were traced" in s["ROOT_TOOLS"]
    assert "not counting tests of a mitigation or control runs" in s["NUMBERS_BODY"]
    assert s["NUMBERS_MITIGATIONS"] == ("226 such tests were run: 187 held, 38 did not, and in 1 nothing fired "
                                        "without the switch either.")


def test_a_tool_page_lists_what_every_run_was_given_and_what_the_lab_notes_say(tmp_path):
    d = make_results(tmp_path)
    doc = json.loads((d / "git.json").read_text())
    doc["env"] = {"GIT_CACHE": "$HOME/cache", "OFFLINE": "1"}
    doc["labs"][0]["notes"] = "Runs are made as root."
    doc["labs"][0]["env"] = {"SWITCH": "on"}
    (d / "git.json").write_text(json.dumps(doc))
    out = tmp_path / "out"
    write_report(str(d), str(out))
    page = (out / "git.md").read_text()
    assert "Every run has these variables set: `GIT_CACHE=$HOME/cache`, `OFFLINE=1`." in page
    assert "Runs are made as root." in page
    assert "Every run in this lab has `SWITCH=on` set" in page
