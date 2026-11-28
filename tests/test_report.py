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
