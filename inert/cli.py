"""Command line: python -m inert {check,probe,lab,run,report} ..."""
from __future__ import annotations

import argparse
import glob
import json
import os
import platform
import sys
import time

from . import __version__, sandbox
from .labs import LOOKING, LabError, display, load_tool, run_lab, run_probe, tool_version
from .stage import LAYOUTS

GLYPH = {"ok": " ok ", "new": " new", "CHANGED": "DIFF", "skipped": "skip", "error": " ERR"}


def _tools(paths):
    out = []
    for p in paths:
        hits = sorted(glob.glob(os.path.join(p, "*.toml"))) if os.path.isdir(p) else [p]
        for h in hits:
            out.append(load_tool(h))
    return out


def _print_probe(doc, r):
    print("probe %s/%s [%s]: %s" % (doc["tool"]["id"], r["id"], r["layout"], r["command"]))
    if r.get("status") != "ok":
        print("   skipped: %s" % r.get("skip_reason"))
        return
    cwd = r["cwd"]
    print("   looked for %d name(s) in the working directory%s" % (
        len(cwd), "; also listed it" if r["lists_cwd"] else ""))
    for name, b in cwd.items():
        lv = r["up"].get(name)
        up = ""
        if lv:
            up = "   also %d level(s) up" % max(lv) + (" (to /)" if name in r["reaches_root"] else "")
        print("     %-44s %s%s" % (name, ",".join(b["calls"]), up))
    only_up = [n for n in r["up"] if n not in cwd]
    for name in only_up:
        print("     ^ %-42s levels %s" % (name, r["up"][name]))
    if r["exec_in_tree"]:
        print("   tried to EXECUTE from the tree: %s" % r["exec_in_tree"])
    if r["programs"]:
        print("   programs run: %s" % " ".join(r["programs"][:20]))


def _print_lab(doc, lr, verbose):
    print("lab %s/%s  (%s; arrives by %s)" % (doc["tool"]["id"], lr["id"], lr["title"], lr["arrives"]))
    for r in lr["runs"]:
        st = r["status"]
        verdict = r.get("verdict", "-")
        tag = "  recipe" if "recipe" in r else ""
        print("   [%s] %-5s %-8s %s%s" % (GLYPH.get(st, st), verdict, r["intent"], r["command"], tag))
        if st == "skipped":
            print("          %s" % r["skip_reason"])
        if st == "error":
            print("          %s" % r["error"])
        if st == "CHANGED" and r.get("matched") is False and r["expect"] == verdict:
            print("          verdict as expected, but the output no longer matches the recorded message")
        elif st == "CHANGED":
            print("          expected %s, measured %s" % (r["expect"], verdict))
        if verbose and st not in ("skipped", "error"):
            for line in (r.get("evidence") or "").splitlines():
                print("          | " + line)
            for line in (r.get("output") or "").splitlines()[-12:]:
                print("          > " + line)
        if r.get("kept"):
            print("          kept: %s" % r["kept"])


def cmd_check(a):
    n = 0
    for doc in _tools(a.paths):
        labs, runs = len(doc["lab"]), sum(len(l["run"]) for l in doc["lab"])
        print("%-28s ok  %2d probes, %2d labs, %3d runs" % (os.path.basename(doc["path"]), len(doc["probe"]), labs, runs))
        for lab in doc["lab"]:
            if not (any(r.get("expect") == "fires" for r in lab["run"]) or any("match" in r for r in lab["run"])
                    or "paired_with" in lab):
                print("   note: lab %r has no positive control yet (no run expected to fire, no match, no pairing)"
                      % lab["id"])
            for r in lab["run"]:
                if "expect" not in r:
                    print("   note: %s/%s has no expect yet" % (lab["id"], r["id"]))
        n += 1
    print("%d file(s) valid" % n)
    return 0


def cmd_bless(a):
    from .bless import bless_text
    for doc in _tools(a.paths):
        verdicts = {}
        for lab in doc["lab"]:
            if not any("expect" not in r for r in lab["run"]):
                continue
            lr = run_lab(doc, lab, real_home=False)
            for r in lr["runs"]:
                if r["status"] == "new":
                    verdicts[(lab["id"], r["id"])] = r["verdict"]
                    print("   %s/%s -> %s" % (lab["id"], r["id"], r["verdict"]))
                elif r["status"] in ("error", "skipped"):
                    print("   %s/%s not blessed: %s" % (lab["id"], r["id"], r.get("error") or r.get("skip_reason")))
        with open(doc["path"]) as fh:
            text = fh.read()
        new, n = bless_text(text, verdicts)
        if n:
            with open(doc["path"], "w") as fh:
                fh.write(new)
        print("%s: %d expectation(s) written" % (doc["path"], n))
    return 0


def cmd_probe(a):
    layouts = LAYOUTS if a.layout == "both" else (a.layout,)
    for doc in _tools(a.paths):
        for probe in doc["probe"]:
            if a.id and probe["id"] != a.id:
                continue
            for layout in layouts:
                r = run_probe(doc, probe, layout=layout, real_home=a.home == "real")
                if a.json:
                    print(json.dumps(r, indent=1))
                else:
                    _print_probe(doc, r)
    return 0


def cmd_lab(a):
    bad = 0
    for doc in _tools(a.paths):
        for lab in doc["lab"]:
            if a.lab and lab["id"] != a.lab:
                continue
            lr = run_lab(doc, lab, real_home=a.home == "real", only=a.run, keep=a.keep)
            if a.json:
                print(json.dumps(lr, indent=1))
            else:
                _print_lab(doc, lr, a.verbose)
            bad += sum(r["status"] in ("CHANGED", "error") for r in lr["runs"])
    return 1 if bad else 0


def host_info():
    info = {"when": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "system": platform.system(),
            "release": platform.release(), "machine": platform.machine(),
            "python": platform.python_version(), "inert": __version__, "uid_is_root": os.geteuid() == 0,
            "sandbox": sandbox.active()}
    try:
        with open("/etc/os-release") as fh:
            for line in fh:
                if line.startswith("PRETTY_NAME="):
                    info["os"] = line.split("=", 1)[1].strip().strip('"')
    except OSError:
        pass
    return info


def cmd_run(a):
    os.makedirs(a.out, exist_ok=True)
    bad = 0
    with open(os.path.join(a.out, "host.json"), "w") as fh:
        json.dump(host_info(), fh, indent=1)
    for doc in _tools(a.paths):
        tid = doc["tool"]["id"]
        t0 = time.time()
        res = {"tool": {k: doc["tool"][k] for k in ("id", "name") }, "version": tool_version(doc),
               "docs": doc["tool"].get("docs"), "notes": doc["tool"].get("notes", "").strip(),
               "env": {k: display(v) for k, v in (doc["tool"].get("env") or {}).items()},
               "probes": [], "labs": []}
        if not a.no_probes:
            for probe in doc["probe"]:
                for layout in LAYOUTS:
                    res["probes"].append(run_probe(doc, probe, layout=layout, real_home=a.home == "real"))
        for lab in doc["lab"]:
            lr = run_lab(doc, lab, real_home=a.home == "real")
            lr["docs"] = lab.get("docs", [])
            lr["why"] = lab.get("why", "")
            lr["notes"] = lab.get("notes", "").strip()
            lr["env"] = {k: display(v) for k, v in (lab.get("env") or {}).items()}
            res["labs"].append(lr)
        with open(os.path.join(a.out, tid + ".json"), "w") as fh:
            json.dump(res, fh, indent=1, sort_keys=True)
        runs = [r for l in res["labs"] for r in l["runs"]]
        counts = {s: sum(r["status"] == s for r in runs) for s in ("ok", "new", "CHANGED", "skipped", "error")}
        bad += counts["CHANGED"] + counts["error"]
        print("%-14s %-34s %3d probes  runs: %s  (%.0fs)" % (
            tid, res["version"][:34], len(res["probes"]),
            " ".join("%s=%d" % kv for kv in counts.items() if kv[1]), time.time() - t0), flush=True)
    return 1 if bad else 0


def cmd_audit(a):
    """Run the labs against this machine and say what matters: which looking and
    checking commands ran the canary here, and where this machine differs from
    the verdicts recorded in the lab files."""
    real = a.home == "real"
    fired, differs, skipped, left_out, total, unreviewed = [], [], set(), 0, 0, []
    for doc in _tools(a.paths):
        name = doc["tool"]["name"]
        if real and not doc["tool"].get("real_home_ok"):
            unreviewed.append(name)
            continue
        for lab in doc["lab"]:
            lr = run_lab(doc, lab, real_home=real, intents=LOOKING)
            for r in lr["runs"]:
                if r.get("needs_empty_home"):
                    left_out += 1
                    continue
                if r["status"] == "skipped":
                    skipped.add(name)
                    continue
                if r["status"] == "error":
                    differs.append((name, r["command"], lab["title"], "error: " + r["error"][:120]))
                    continue
                total += 1
                is_control = r.get("note", "").lower().startswith("control")
                if r["verdict"] == "fires" and r["intent"] in ("inspect", "check") and "recipe" not in r and not is_control:
                    fired.append((name, r["command"], lab["title"], lab["arrives"]))
                if r["status"] == "CHANGED":
                    differs.append((name, r["command"], lab["title"],
                                    "reference: %s, here: %s" % (r["expect"], r["verdict"])))
        print("  measured %s" % name, file=sys.stderr, flush=True)
    print("%d looking and checking runs measured with %s." % (
        total, "your environment and HOME" if real else "an empty HOME and a minimal environment"))
    if left_out:
        print("%d run%s left out: a command that writes to the home directory or to user-level configuration, "
              "that needs a home directory prepared by its lab, or that runs on a terminal, is only run with "
              "an empty HOME." % (left_out, "" if left_out == 1 else "s"))
    if skipped:
        print("Not installed, skipped: %s." % ", ".join(sorted(skipped)))
    if unreviewed:
        print("Not reviewed for use with a real home directory, so not run: %s." % "; ".join(unreviewed))
    print()
    print("Commands for looking or checking that ran the canary here (%d):" % len(fired))
    for name, cmd, title, arrives in fired:
        print("  %-18s %-52s <- %s [%s]" % (name[:18], cmd[:52], title[:70], arrives))
    print()
    print("Where this machine differs from the reference verdicts (%d):" % len(differs))
    for name, cmd, title, what in differs:
        print("  %-18s %-52s %s  (%s)" % (name[:18], cmd[:52], what, title[:60]))
    if not differs:
        print("  nothing: every verdict matches the lab files.")
    return 1 if differs else 0


def cmd_report(a):
    from .report import document_numbers, fill_numbers, write_report
    write_report(a.results, a.out)
    if a.fill:
        values = document_numbers(a.results)
        for path in a.fill:
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            try:
                new = fill_numbers(text, values)
            except KeyError as e:
                print("inert: %s has a marked span %s with no value in %s" % (path, e, a.results), file=sys.stderr)
                return 1
            if new != text:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(new)
                print("updated the numbers in %s" % path)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="inert", description="Measure which commands a directory can make run code.")
    ap.add_argument("--version", action="version", version=__version__)
    ap.add_argument("--sandbox", choices=("auto", "on", "off"), default="auto",
                    help="run every lab command with the file system read-only outside scratch space "
                         "(needs Linux and root; auto = use it when it works)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("check", help="validate lab files without running anything")
    s.add_argument("paths", nargs="+")
    s.set_defaults(fn=cmd_check)

    s = sub.add_parser("bless", help="record current verdicts as expect= lines (review them first)")
    s.add_argument("paths", nargs="+")
    s.set_defaults(fn=cmd_bless)

    s = sub.add_parser("probe", help="trace commands in an empty directory")
    s.add_argument("paths", nargs="+")
    s.add_argument("--id")
    s.add_argument("--layout", choices=LAYOUTS + ("both",), default="outside")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_probe, home="isolated")

    s = sub.add_parser("lab", help="plant files and see whether the canary fires")
    s.add_argument("paths", nargs="+")
    s.add_argument("--lab")
    s.add_argument("--run")
    s.add_argument("--home", choices=("isolated", "real"), default="isolated",
                   help="real: your environment and HOME, looking and checking runs only (see audit)")
    s.add_argument("--keep", action="store_true", help="keep the stage directory for inspection")
    s.add_argument("-v", "--verbose", action="store_true")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_lab)

    s = sub.add_parser("run", help="run all probes and labs, write JSON results")
    s.add_argument("paths", nargs="+")
    s.add_argument("--out", required=True)
    s.add_argument("--no-probes", action="store_true")
    s.set_defaults(fn=cmd_run, home="isolated")     # results meant for sharing never see a real home

    s = sub.add_parser("audit", help="run the looking and checking commands here; say what fires and what differs")
    s.add_argument("paths", nargs="+")
    s.add_argument("--home", choices=("isolated", "real"), default="isolated",
                   help="isolated (default): empty HOME, minimal environment; real: your environment and HOME "
                        "(runs that would write to your home directory are left out)")
    s.set_defaults(fn=cmd_audit)

    s = sub.add_parser("report", help="turn a results directory into Markdown tables")
    s.add_argument("results")
    s.add_argument("--out", required=True)
    s.add_argument("--fill", nargs="*", default=[], metavar="FILE",
                   help="documents whose <!--n:KEY-->...<!--/n--> spans are rewritten from these results")
    s.set_defaults(fn=cmd_report)

    a = ap.parse_args(argv)
    sandbox.mode = a.sandbox
    if a.cmd in ("probe", "lab", "bless", "run", "audit"):
        try:
            boxed = sandbox.active()
        except RuntimeError as e:
            print("inert: %s" % e, file=sys.stderr)
            return 2
        if not boxed and a.sandbox != "off":
            print("inert: no sandbox available (it needs root and a working `unshare -m`); lab commands run with "
                  "%s" % ("root's full write access" if os.geteuid() == 0 else "your own write access"),
                  file=sys.stderr)
    try:
        return a.fn(a)
    except LabError as e:
        print("inert: %s" % e, file=sys.stderr)
        return 2
