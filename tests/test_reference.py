"""The lab files and the reference results, held to what `audit --home real` promises.

With a real home directory, a run is left out when its own command line would
write there. What that rule cannot see is a *tool* that writes a personal file
by itself: a shell history, an editor's state file. Every run with an empty
HOME records the files that appeared in it, so the reference results can say
whether any looking or checking run that the written rule lets through did
that. This covers every tool, although only tools marked ``real_home_ok`` are
ever given a real home: it is what a lab author checks first before asking
for that mark, and it cannot show what a tool does to files that already
exist.
"""
import glob
import json
import os
import re

from inert.labs import LOOKING, load_tool, touches_user_state

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Caches and bookkeeping that a tool keeps for itself. Writing these is what
# the tool does for any project; it is not the lab reaching into the home.
TOOLS_OWN = (
    ".cache/",
    ".cargo/.global-cache", ".cargo/.package-cache",
    ".config/composer/", ".local/share/composer/",
    ".config/go/telemetry/", "go/pkg/mod/",
    ".config/hatch/",
    ".ipython/profile_default/startup/", ".local/share/jupyter/",
)
# Files in a directory the lab itself chose inside its run's HOME. With a real
# home these still land in the run's scratch directory, because {{HOME}} is
# that directory in both modes.
LABS_OWN = (
    "__pycache__/",      # byte-code beside a file passed as {{HOME}}/name.py
    "jest_0/",           # labs/jest.toml points TMPDIR at {{HOME}}
)


def _texts(spec):
    out = [spec[k] for k in ("sh", "stdin") if k in spec]
    if "argv" in spec:
        out.append(" ".join(spec["argv"]))
    out += [" ".join(step) for step in spec.get("setup", []) + spec.get("prepare", [])]
    out += list((spec.get("env") or {}).values())
    return out


def _results():
    for path in sorted(glob.glob(os.path.join(ROOT, "results", "reference", "*.json"))):
        with open(path, encoding="utf-8") as fh:
            res = json.load(fh)
        if "labs" in res:
            yield res, load_tool(os.path.join(ROOT, "labs", res["tool"]["id"] + ".toml"))


def test_no_run_that_a_real_home_audit_makes_left_a_personal_file_in_its_home():
    problems, seen = [], 0
    for res, doc in _results():
        labs = {lab["id"]: lab for lab in doc["lab"]}
        for lab_res in res["labs"]:
            lab = labs[lab_res["id"]]
            around = {k: v for k, v in lab.items() if k != "run"}
            for r in lab_res["runs"]:
                if r["intent"] not in LOOKING or not r.get("home_writes"):
                    continue
                run = next(x for x in lab["run"] if x["id"] == r["id"])
                if touches_user_state(run, lab):
                    continue                      # a real-home audit leaves this run out
                seen += 1
                named = set()
                for text in _texts(run) + _texts(around) + _texts(doc["tool"]):
                    named |= set(re.findall(r"\{\{HOME\}\}/([^/\s\"']+)", text))
                for path in r["home_writes"]:
                    if path.split("/")[0] in named or path.startswith(TOOLS_OWN + LABS_OWN):
                        continue
                    problems.append("%s/%s/%s (%s) left %s" % (doc["tool"]["id"], lab["id"], r["id"], r["command"], path))
    assert seen > 50, "the reference results carry no record of home writes"
    assert problems == []


def test_every_run_marked_for_an_empty_home_is_one_a_real_home_audit_would_otherwise_make():
    """The mark is for looking and checking runs; on anything else it would be dead text."""
    stray = []
    for path in sorted(glob.glob(os.path.join(ROOT, "labs", "*.toml"))):
        doc = load_tool(path)
        for lab in doc["lab"]:
            for run in lab["run"]:
                if run.get("empty_home_only") and run["intent"] not in LOOKING:
                    stray.append("%s/%s/%s" % (doc["tool"]["id"], lab["id"], run["id"]))
    assert stray == []
