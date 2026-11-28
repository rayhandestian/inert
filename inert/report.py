"""Turn a results directory into Markdown.

    README.md      the summary tables
    <tool>.md      every lab and probe of one tool
    runs.json      every run as one flat list, for anyone who wants the data
"""
from __future__ import annotations

import glob
import json
import os

ARRIVAL_ORDER = {"clone": 0, "archive": 1, "ancestor": 2}
ARRIVAL_TEXT = {"clone": "a fresh `git clone`", "archive": "an unpacked archive or copied folder",
                "ancestor": "a parent directory"}
INTENT_TEXT = {
    "inspect": "looking, not touching",
    "check": "linting, type-checking, test discovery",
    "sync": "fetching or installing",
    "edit": "changing local state",
    "build": "building, testing, running",
}


def collect(results_dir: str) -> dict:
    """Load a results directory. Returns {"host": …, "tools": […], "rows": […], "shadow": […]}."""
    host = {}
    hp = os.path.join(results_dir, "host.json")
    if os.path.exists(hp):
        with open(hp) as fh:
            host = json.load(fh)
    tools, rows, shadow = [], [], []
    for path in sorted(glob.glob(os.path.join(results_dir, "*.json"))):
        name = os.path.basename(path)
        if name in ("host.json", "runs.json"):
            continue
        with open(path) as fh:
            doc = json.load(fh)
        if name.startswith("python-shadow"):
            shadow.append(doc)
            continue
        if "tool" not in doc:
            continue
        tools.append(doc)
        for lab in doc.get("labs", []):
            for run in lab["runs"]:
                row = {"tool": doc["tool"]["id"], "tool_name": doc["tool"]["name"], "version": doc.get("version", ""),
                       "lab": lab["id"], "title": lab["title"], "arrives": lab["arrives"],
                       "why": lab.get("why", ""), "docs": lab.get("docs", []), "run": run["id"]}
                for k in ("command", "exact", "intent", "verdict", "expect", "status", "recipe", "note", "matched",
                          "pty", "skip_reason", "error", "evidence"):
                    if k in run:
                        row[k] = run[k]
                rows.append(row)
    shadow.sort(key=lambda d: tuple(int(x) for x in d.get("python", "0").split(".")[:2]))
    return {"host": host, "tools": tools, "rows": rows, "shadow": shadow}


def _measured(r: dict) -> bool:
    return r.get("status") in ("ok", "new", "CHANGED") and "verdict" in r


def _control(r: dict) -> bool:
    """A run whose note starts with "control" exists to show a plant is live, not as a finding."""
    return r.get("note", "").lower().startswith("control")


def fired(rows: list, intent: str) -> list:
    """Runs of one intent where the canary ran, mitigation tests excluded, clone-delivered first."""
    out = [r for r in rows if _measured(r) and r["intent"] == intent and r["verdict"] == "fires"
           and "recipe" not in r and not _control(r)]
    return sorted(out, key=lambda r: (ARRIVAL_ORDER[r["arrives"]], r["tool"]))


def stayed_inert(rows: list, intent: str) -> list:
    out = [r for r in rows if _measured(r) and r["intent"] == intent and r["verdict"] == "inert"
           and "recipe" not in r and not _control(r)]
    return sorted(out, key=lambda r: (ARRIVAL_ORDER[r["arrives"]], r["tool"]))


def recipes(rows: list) -> tuple:
    """(held, failed): mitigation runs where the canary stayed quiet, and where it ran anyway."""
    rec = [r for r in rows if _measured(r) and "recipe" in r]
    key = lambda r: (r["tool"], r["lab"])   # noqa: E731
    return (sorted([r for r in rec if r["verdict"] == "inert"], key=key),
            sorted([r for r in rec if r["verdict"] == "fires"], key=key))


def watchlist(data: dict) -> list:
    """Planted paths of every lab in which a non-control, non-mitigation run fired.

    This is the list a reviewer or a scanner should look for: each entry is a
    path that, in a measured experiment, was part of making a real tool run
    the canary.
    """
    out = []
    for tool in data["tools"]:
        for lab in tool.get("labs", []):
            hits = [r for r in lab["runs"] if r.get("verdict") == "fires" and "recipe" not in r and not _control(r)]
            if not hits:
                continue
            for path in lab.get("plants", []):
                out.append({"tool": tool["tool"]["id"], "lab": lab["id"], "path": path, "arrives": lab["arrives"],
                            "title": lab["title"],
                            "intents": sorted({r["intent"] for r in hits}),
                            "fired_for": [r["command"] for r in hits]})
    return sorted(out, key=lambda w: (ARRIVAL_ORDER[w["arrives"]], w["tool"], w["path"]))


def code(text: str) -> str:
    """Inline code that is safe inside a Markdown table cell."""
    text = " ".join(text.split()).replace("|", "\\|")
    return "`` %s ``" % text if "`" in text else "`%s`" % text


def cell(text: str) -> str:
    return " ".join(str(text).split()).replace("|", "\\|")


def _table(header: list, body: list) -> list:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(row) + " |" for row in body]
    return out + [""]


def _link(r: dict) -> str:
    return "[%s](%s.md#%s)" % (cell(r["title"]), r["tool"], r["lab"])


def _fired_table(rows: list) -> list:
    body = []
    for r in rows:
        note = cell(r.get("note", ""))
        if r.get("pty"):
            note = ("on a terminal. " + note).strip()
        body.append([r["tool_name"], code(r["command"]), _link(r), r["arrives"], note])
    return _table(["tool", "command", "what was in the directory", "arrives by", "note"], body)


def _probe_summary(tool: dict) -> list:
    """One line per name the tool looked for in an empty directory, merged over probes and layouts."""
    names: dict = {}
    for p in tool.get("probes", []):
        if p.get("status") != "ok":
            continue
        top = max((max(v) for v in p["up"].values()), default=0)
        for name, b in p["cwd"].items():
            n = names.setdefault(name, {"cmds": [], "up": 0, "root": False, "home_stop": False})
            if p["command"] not in n["cmds"]:
                n["cmds"].append(p["command"])
            lv = p["up"].get(name, [])
            if lv:
                n["up"] = max(n["up"], max(lv))
            if name in p.get("reaches_root", []):
                n["root"] = True
            if p.get("home_level") and lv and max(lv) == p["home_level"] and name not in p.get("reaches_root", []):
                n["home_stop"] = True
        for name, lv in p["up"].items():
            if name not in p["cwd"] and p.get("home_level") not in lv:
                n = names.setdefault(name, {"cmds": [], "up": 0, "root": False, "home_stop": False, "only_up": True})
                if p["command"] not in n["cmds"]:
                    n["cmds"].append(p["command"])
                n["up"] = max(n["up"], max(lv))
                if name in p.get("reaches_root", []):
                    n["root"] = True
    return names


def _reach(n: dict) -> str:
    if n["root"]:
        return "every parent, up to `/`"
    if n.get("home_stop"):
        return "parents up to the home directory"
    if n["up"]:
        return "%d level%s up" % (n["up"], "" if n["up"] == 1 else "s")
    return "this directory only"


def _tool_page(tool: dict, rows: list) -> str:
    tid = tool["tool"]["id"]
    out = ["# %s" % tool["tool"]["name"], "", "Measured version: `%s`" % (tool.get("version") or "unknown"), ""]
    if tool.get("docs"):
        out += ["Documentation: <%s>" % tool["docs"], ""]
    out += ["Generated from `labs/%s.toml` by `python3 -m inert report`. Do not edit by hand." % tid, ""]

    names = _probe_summary(tool)
    probes = [p for p in tool.get("probes", []) if p.get("status") == "ok" and p["layout"] == "outside"]
    if probes:
        out += ["## What it looks for in an empty directory", "",
                "Traced with `strace`: " + ", ".join(code(p["command"]) for p in probes) + ".", ""]
        if names:
            body = [[code(name), _reach(n), ", ".join(code(c) for c in n["cmds"][:4]) + (" …" if len(n["cmds"]) > 4 else "")]
                    for name, n in sorted(names.items())]
            out += _table(["name", "also searched in", "by"], body)
        else:
            out += ["Nothing. None of these commands looked for any file in the working directory or its parents.", ""]
        listers = [p["command"] for p in probes if p.get("lists_cwd")]
        if listers:
            out += ["Lists the directory (so may react to names not shown above): " +
                    ", ".join(code(c) for c in listers) + ".", ""]
        ex = [(p["command"], e) for p in probes for e in p.get("exec_in_tree", [])]
        if ex:
            out += ["Tried to execute a program from the tree: " +
                    "; ".join("%s → %s" % (code(c), code(e["path"])) for c, e in ex) + ".", ""]

    out += ["## Labs", ""]
    for lab in tool.get("labs", []):
        out += ['### <a id="%s"></a>%s' % (lab["id"], lab["title"]), ""]
        if lab.get("why"):
            out += [lab["why"], ""]
        out += ["Arrives by %s (delivered with %s)." % (ARRIVAL_TEXT[lab["arrives"]], lab.get("delivery", "?")), ""]
        if lab.get("docs"):
            out += ["Documented: " + " · ".join("<%s>" % d for d in lab["docs"]), ""]
        body = []
        for r in lab["runs"]:
            if r.get("status") == "skipped":
                body.append([code(r["command"]), r["intent"], "skipped", cell(r.get("skip_reason", ""))])
                continue
            if r.get("status") == "error":
                body.append([code(r["command"]), r["intent"], "error", cell(r.get("error", ""))[:200]])
                continue
            verdict = "**fires**" if r["verdict"] == "fires" else "inert"
            notes = []
            if "recipe" in r:
                notes.append("mitigation: " + cell(r["recipe"]))
            if r.get("pty"):
                notes.append("on a terminal")
            if r.get("note"):
                notes.append(cell(r["note"]))
            if r.get("matched") is True:
                notes.append("tool printed its refusal")
            if r.get("status") == "CHANGED" and r.get("matched") is False and r.get("expect") == r.get("verdict"):
                notes.append("the tool did not print the recorded message")
            elif r.get("status") == "CHANGED":
                notes.append("differs from the recorded expectation (%s)" % r.get("expect"))
            body.append([code(r["command"]), r["intent"], verdict, "; ".join(notes)])
        out += _table(["command", "intent", "verdict", ""], body)
    return "\n".join(out)


def _shadow_section(shadow: list) -> list:
    if not shadow:
        return []
    out = ["## Python: how many module names the directory can shadow", "",
           "From `studies/python_shadow.py`. Each cell is the number of top-level module names that the command",
           "looked up in the working directory before the standard library. `n/a` means the module is not",
           "installed for that interpreter.", ""]
    vers = [d["python"] for d in shadow]
    labels = [c["command"] for c in shadow[0]["commands"]]
    body = []
    for i, label in enumerate(labels):
        cells = []
        for d in shadow:
            g = d["commands"][i]["guards"]["(none)"]
            cells.append("n/a" if (g["exit"] and "No module named" in g.get("tail", "")) else str(len(g["shadowable"])))
        body.append([code(label)] + cells)
    out += _table(["command"] + vers, body)

    # names shadowable for every -m command, per version
    out += ["Names shadowable for **every** `python -m …` that ran:", ""]
    for d in shadow:
        sets = [set(c["guards"]["(none)"]["shadowable"]) for c in d["commands"]
                if " -m " in c["command"] and not (c["guards"]["(none)"]["exit"] and
                                                  "No module named" in c["guards"]["(none)"].get("tail", ""))]
        common = sorted(set.intersection(*sets)) if sets else []
        out.append("- %s: %s" % (d["python"], ", ".join(code(n) for n in common) or "none"))
    out.append("")

    out += ["With a guard (`-I`, `-P`, `PYTHONSAFEPATH=1`), every command above drops to 0, except:", ""]
    seen = False
    for d in shadow:
        for c in d["commands"]:
            for g in ("-I", "-P", "PYTHONSAFEPATH=1"):
                r = c["guards"].get(g)
                if r and r["shadowable"]:
                    out.append("- %s, %s with `%s`: %s" % (d["python"], code(c["command"]), g,
                                                          ", ".join(code(n) for n in r["shadowable"][:6]) +
                                                          (" …" if len(r["shadowable"]) > 6 else "")))
                    seen = True
    if not seen:
        out.append("- none")
    out.append("")
    phantom = sorted({n for d in shadow for c in d["commands"] for n in c["guards"]["(none)"].get("phantom", [])})
    if phantom:
        out += ["Names looked up that do not exist on this platform at all (a file with that name in the directory "
                "is simply imported): " + ", ".join(code(n) for n in phantom) + ".", ""]
    return out


def write_report(results_dir: str, out_dir: str) -> None:
    data = collect(results_dir)
    rows, tools, host = data["rows"], data["tools"], data["host"]
    os.makedirs(out_dir, exist_ok=True)

    measured = [r for r in rows if _measured(r)]
    out = ["# Results", "",
           "Generated by `python3 -m inert report`. Do not edit by hand.", "",
           "Measured %s on %s (%s), Python %s." % (host.get("when", "?"), host.get("os", host.get("system", "?")),
                                                   host.get("machine", "?"), host.get("python", "?")), "",
           "%d tools, %d labs, %d measured runs. The canary ran in %d of them." % (
               len(tools), sum(len(t.get("labs", [])) for t in tools), len(measured),
               sum(r["verdict"] == "fires" for r in measured)), ""]

    changed = [r for r in rows if r.get("status") == "CHANGED"]
    errors = [r for r in rows if r.get("status") == "error"]
    if changed or errors:
        out += ["> **This run differs from the recorded expectations.** %d verdict(s) differ from the recorded expectation "
                "and %d run(s) could not be set up. See the tool pages." % (len(changed), len(errors)), ""]

    out += ["## Tools and versions", ""]
    body = []
    for t in tools:
        runs = [r for r in rows if r["tool"] == t["tool"]["id"] and _measured(r)]
        body.append(["[%s](%s.md)" % (t["tool"]["name"], t["tool"]["id"]), code(t.get("version") or "not installed"),
                     str(len(t.get("labs", []))), str(len(runs)), str(sum(r["verdict"] == "fires" for r in runs))])
    out += _table(["tool", "version", "labs", "runs", "fired"], body)

    for intent in ("inspect", "check"):
        f = fired(rows, intent)
        out += ["## Commands for %s, that ran the canary (%d)" % (INTENT_TEXT[intent], len(f)), ""]
        out += _fired_table(f)

    for intent in ("sync", "edit", "build"):
        f = fired(rows, intent)
        out += ["## Commands for %s, that ran the canary (%d)" % (INTENT_TEXT[intent], len(f)), "",
                "<details><summary>show</summary>", ""]
        out += _fired_table(f)
        out += ["</details>", ""]

    ins = stayed_inert(rows, "inspect") + stayed_inert(rows, "check")
    out += ["## Commands that stayed inert with a live plant in the directory (%d)" % len(ins), "",
            "Each of these ran next to something that does fire for another command in the same lab.", "",
            "<details><summary>show</summary>", ""]
    out += _table(["tool", "command", "what was in the directory", "arrives by", "note"],
                  [[r["tool_name"], code(r["command"]), _link(r), r["arrives"],
                    cell(r.get("note", "")) + (" (tool printed its refusal)" if r.get("matched") else "")] for r in ins])
    out += ["</details>", ""]

    held, failed = recipes(rows)
    out += ["## Mitigations that held (%d)" % len(held), ""]
    out += _table(["tool", "mitigation", "tested as", "against"],
                  [[r["tool_name"], cell(r["recipe"]), code(r["command"]), _link(r)] for r in held])
    out += ["## Mitigations that did not hold (%d)" % len(failed), "",
            "Tested because someone might reasonably expect them to work.", ""]
    out += _table(["tool", "mitigation", "tested as", "against", "note"],
                  [[r["tool_name"], cell(r["recipe"]), code(r["command"]), _link(r), cell(r.get("note", ""))]
                   for r in failed])

    out += ["## What each tool looks for in an empty directory", "",
            "From the `strace` probes. \"Up to `/`\" means the tool checked every parent directory, including",
            "`/tmp` and `/`, for that name.", ""]
    body = []
    for t in tools:
        names = _probe_summary(t)
        if not any(p.get("status") == "ok" for p in t.get("probes", [])):
            continue
        root = sorted(n for n, v in names.items() if v["root"])
        home = sorted(n for n, v in names.items() if v.get("home_stop") and not v["root"])
        here = sorted(n for n, v in names.items() if not v["root"] and not v.get("home_stop"))
        show = lambda xs: (", ".join(code(x) for x in xs[:8]) + (" … (%d)" % len(xs) if len(xs) > 8 else "")) or "–"  # noqa: E731
        body.append(["[%s](%s.md)" % (t["tool"]["name"], t["tool"]["id"]), show(root), show(home), show(here)])
    out += _table(["tool", "searched for in every parent up to `/`", "up to the home directory", "this directory or a few levels"], body)

    out += _shadow_section(data["shadow"])

    with open(os.path.join(out_dir, "README.md"), "w") as fh:
        fh.write("\n".join(out))
    for t in tools:
        with open(os.path.join(out_dir, t["tool"]["id"] + ".md"), "w") as fh:
            fh.write(_tool_page(t, rows))
    wl = watchlist(data)
    with open(os.path.join(out_dir, "watchlist.json"), "w") as fh:
        json.dump(wl, fh, indent=1, sort_keys=True)
    lines = ["# Watchlist", "",
             "Generated by `python3 -m inert report`. Do not edit by hand.", "",
             "Every path below was planted in an experiment in which a real tool then ran the canary.",
             "The path alone proves nothing about a given repository: most of these files are ordinary and",
             "usually harmless. It is a list of where to look, with the command that made each one matter.",
             "Many names are only examples of a pattern (any module name Python imports, any hook name, any",
             "directory shaped like a repository), so read the linked lab before turning a row into a rule.", ""]
    body = [[code(w["path"]), w["arrives"], ", ".join(w["intents"]),
             ", ".join(code(c) for c in w["fired_for"][:3]) + (" …" if len(w["fired_for"]) > 3 else ""),
             "[%s](%s.md#%s)" % (w["tool"], w["tool"], w["lab"])] for w in wl]
    lines += _table(["path in the directory", "arrives by", "fired for commands meant for", "for example", "lab"], body)
    with open(os.path.join(out_dir, "WATCHLIST.md"), "w") as fh:
        fh.write("\n".join(lines))
    flat = [{k: v for k, v in r.items() if k not in ("evidence",)} for r in rows]
    with open(os.path.join(out_dir, "runs.json"), "w") as fh:
        json.dump(flat, fh, indent=1, sort_keys=True)
