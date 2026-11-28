"""Turn a results directory into Markdown.

    README.md      the summary tables
    <tool>.md      every lab and probe of one tool
    runs.json      every run as one flat list, for anyone who wants the data
"""
from __future__ import annotations

import glob
import json
import os
import re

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
                          "pty", "skip_reason", "error", "evidence", "exit", "timed_out"):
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


def _live_labs(rows: list) -> set:
    """(tool, lab) pairs in which at least one run without a mitigation ran the canary."""
    return {(r["tool"], r["lab"]) for r in rows
            if _measured(r) and r["verdict"] == "fires" and "recipe" not in r}


def recipes(rows: list) -> tuple:
    """(held, failed): mitigation runs where the canary stayed quiet, and where it ran anyway.

    A mitigation only counts as having held in a lab where the canary does run
    without it; otherwise there was nothing to hold. Those are returned by
    ``recipes_untested``.
    """
    live = _live_labs(rows)
    rec = [r for r in rows if _measured(r) and "recipe" in r]
    key = lambda r: (r["tool"], r["lab"])   # noqa: E731
    return (sorted([r for r in rec if r["verdict"] == "inert" and (r["tool"], r["lab"]) in live], key=key),
            sorted([r for r in rec if r["verdict"] == "fires"], key=key))


def recipes_untested(rows: list) -> list:
    live = _live_labs(rows)
    return sorted([r for r in rows if _measured(r) and "recipe" in r and r["verdict"] == "inert"
                   and (r["tool"], r["lab"]) not in live], key=lambda r: (r["tool"], r["lab"]))


def headline(data: dict) -> dict:
    """The numbers quoted in the README, computed in one place."""
    rows, tools = data["rows"], data["tools"]
    measured = [r for r in rows if _measured(r)]
    plain = [r for r in measured if "recipe" not in r and not _control(r)]
    look = [r for r in plain if r["intent"] == "inspect"]
    check = [r for r in plain if r["intent"] == "check"]
    hit = lambda rs: [r for r in rs if r["verdict"] == "fires"]   # noqa: E731
    held, failed = recipes(rows)
    with_labs = [t for t in tools if t.get("labs")]
    root_tools = [t["tool"]["id"] for t in tools
                  if any(v["reach"] == "root" for v in _probe_summary(t).values())]
    traced = [t for t in tools if any(p.get("status") == "ok" for p in t.get("probes", []))]
    nothing_to_stop = recipes_untested(rows)
    return {
        "traced": len(traced), "nothing_to_stop": len(nothing_to_stop),
        "mitigation_runs": len(held) + len(failed) + len(nothing_to_stop),
        "tools": len(tools), "tools_with_labs": len(with_labs), "labs": sum(len(t.get("labs", [])) for t in tools),
        "runs": len(measured), "plain": len(plain), "plain_fired": len(hit(plain)),
        "controls": len([r for r in measured if _control(r) and "recipe" not in r]),
        "look": len(look), "look_fired": len(hit(look)),
        "look_clone": len([r for r in hit(look) if r["arrives"] == "clone"]),
        "check": len(check), "check_fired": len(hit(check)),
        "tools_clone": len({r["tool"] for r in hit(look) + hit(check) if r["arrives"] == "clone"}),
        "mitigations": len(held) + len(failed), "held": len(held), "failed": len(failed),
        "root_tools": len(root_tools),
    }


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


def readme_sentences(h: dict) -> dict:
    """The sentences in README.md that quote numbers, so a test can hold the README to the data."""
    return {
        "NUMBERS_INTRO": "%d tools, %d labs, %s measured runs." % (h["tools"], h["labs"], format(h["runs"], ",")),
        "NUMBERS_BODY": (
            "Of %(look)d measurements of a command meant for **looking** (version, help, status, list, a "
            "prompt, a Tab press), the canary ran in %(look_fired)d. In %(look_clone)d of those the directory "
            "had arrived by plain `git clone`. Of %(check)d measurements of a command for **checking** (lint, "
            "type-check, test discovery), it ran in %(check_fired)d. (That is not counting tests of a "
            "mitigation or control runs.) %(tools_clone)d of the "
            "%(tools_with_labs)d tools that have labs had at least one looking or checking command run the "
            "canary from a clone; %(traced_only)d more tools were only traced." % dict(
                h, traced_only=h["tools"] - h["tools_with_labs"])),
        "ROOT_TOOLS": ("%d of the %d tools that were traced looked in every parent directory, without a gap, "
                       "up to `/` for at least one of their files." % (h["root_tools"], h["traced"])),
        "NUMBERS_MITIGATIONS": ("%d such tests were run: %d held, %d did not, and in %d nothing fired without "
                                "the switch either." % (h["mitigation_runs"], h["held"], h["failed"],
                                                        h["nothing_to_stop"])),
    }


def document_numbers(results_dir: str) -> dict:
    """Every generated value the hand-written documents quote, from one results directory."""
    values = readme_sentences(headline(collect(results_dir)))
    audit = os.path.join(results_dir, "audit-git.txt")
    if os.path.exists(audit):
        with open(audit, encoding="utf-8") as fh:
            m = re.search(r"differs from the reference verdicts \((\d+)\)", fh.read())
        if m:
            values["AUDIT_COUNT"] = m.group(1)
    return values


_SPAN = re.compile(r"(<!--n:([A-Z_]+)-->)(.*?)(<!--/n-->)", re.S)


def fill_numbers(text: str, values: dict) -> str:
    """Rewrite each ``<!--n:KEY-->…<!--/n-->`` span of a document with the value for KEY.

    The markers are HTML comments, so they do not show in rendered Markdown.
    A span whose key has no value is an error: a stale number is worse than a
    failed command.
    """
    return _SPAN.sub(lambda m: m.group(1) + values[m.group(2)] + m.group(4), text)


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


def _probe_summary(tool: dict) -> dict:
    """One entry per name the tool looked for in an empty directory, merged over probes and layouts.

    ``reach`` is "root" only if the name was looked for at every level from
    the working directory's parent up to ``/`` without a gap, and "home" only
    for an unbroken run up to the home directory. A tool that reads ``./x``
    and ``~/x`` and nothing in between is "also in the home directory".
    """
    order = ["here", "levels", "home-only", "root-only", "home", "root"]
    names: dict = {}
    for p in tool.get("probes", []):
        if p.get("status") != "ok":
            continue
        top = p.get("levels") or max([max(v) for v in p["up"].values()] + [0])
        home = p.get("home_level")
        for name in set(p["cwd"]) | set(p["up"]):
            lv = set(p["up"].get(name, []))
            run = 0
            while run + 1 in lv:
                run += 1
            if top and run == top:
                reach = "root"
            elif home and run == home:
                reach = "home"
            elif home and lv == {home}:
                reach = "home-only"
            elif top and lv == {top}:
                reach = "root-only"
            elif lv:
                reach = "levels"
            else:
                reach = "here"
            if reach == "home-only" and name not in p["cwd"]:
                continue        # the tool's own file in HOME, nothing to do with the directory
            n = names.setdefault(name, {"cmds": [], "reach": "here", "up": 0})
            if p["command"] not in n["cmds"]:
                n["cmds"].append(p["command"])
            if order.index(reach) > order.index(n["reach"]):
                n["reach"] = reach
            if reach == "levels":
                n["up"] = max(n["up"], max(lv))
    return names


_REACH = {"root": "every parent, up to `/`", "home": "every parent up to the home directory",
          "home-only": "the home directory as well (not the directories between)",
          "root-only": "`/` as well (not the directories between)", "here": "this directory only"}


def _reach(n: dict) -> str:
    if n["reach"] == "levels":
        return "%d level%s up" % (n["up"], "" if n["up"] == 1 else "s")
    return _REACH[n["reach"]]


def _assignments(env: dict) -> str:
    return ", ".join("`%s=%s`" % (k, v) for k, v in env.items())


def _tool_page(tool: dict, rows: list) -> str:
    tid = tool["tool"]["id"]
    out = ["# %s" % tool["tool"]["name"], "", "Measured version: `%s`" % (tool.get("version") or "unknown"), ""]
    if tool.get("docs"):
        out += ["Documentation: <%s>" % tool["docs"], ""]
    out += ["Generated from `labs/%s.toml` by `python3 -m inert report`. Do not edit by hand." % tid, ""]

    if tool.get("notes") or tool.get("env"):
        out += ["## How it was set up", ""]
        for para in re.split(r"\n\s*\n", (tool.get("notes") or "").strip()):
            if para.strip():
                out += [" ".join(para.split()), ""]
        if tool.get("env"):
            out += ["Every run has these variables set: %s." % _assignments(tool["env"]), ""]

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
        uplisters = [p["command"] for p in probes if p.get("lists_up")]
        if uplisters:
            out += ["Lists parent directories too: " + ", ".join(code(c) for c in uplisters) + ".", ""]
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
        if lab.get("notes"):
            out += [" ".join(lab["notes"].split()), ""]
        if lab.get("env"):
            out += ["Every run in this lab has %s set; the commands below show it." % _assignments(lab["env"]), ""]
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
            if r.get("matched") is True and r["verdict"] == "inert":
                notes.append("printed the recorded message")
            if r["verdict"] == "inert" and r.get("exit") not in (0, None):
                notes.append("exit %s" % r["exit"])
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

    out += ["With a guard (`-I`, `-P`, `PYTHONSAFEPATH=1`), every command above drops to 0, except the ones below.",
            "`timeit` and `pydoc` put the working directory back on the path themselves. For `timeit` the count",
            "varies from run to run: it imports more only when it prints its \"results are likely unreliable\" warning.", ""]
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
    h = headline(data)
    out = ["# Results", "",
           "Generated by `python3 -m inert report`. Do not edit by hand.", "",
           "Measured %s on %s (%s), Python %s." % (host.get("when", "?"), host.get("os", host.get("system", "?")),
                                                   host.get("machine", "?"), host.get("python", "?")), "",
           "%(tools)d tools (%(tools_with_labs)d with experiments, the rest traced only), %(labs)d labs, "
           "%(runs)d measured runs: %(plain)d ordinary runs, %(mitigations_all)d tests of a mitigation and "
           "%(controls)d controls. The canary ran in %(plain_fired)d of the ordinary runs." % dict(
               h, mitigations_all=len([r for r in measured if "recipe" in r])), ""]

    changed = [r for r in rows if r.get("status") == "CHANGED"]
    errors = [r for r in rows if r.get("status") == "error"]
    if changed or errors:
        out += ["> **This run differs from the recorded expectations.** %d verdict(s) differ from the recorded expectation "
                "and %d run(s) could not be set up. See the tool pages." % (len(changed), len(errors)), ""]

    out += ["## Tools and versions", ""]
    body = []
    for t in tools:
        runs = [r for r in rows if r["tool"] == t["tool"]["id"] and _measured(r)]
        found = [r for r in runs if r["verdict"] == "fires" and "recipe" not in r and not _control(r)
                 and r["intent"] in ("inspect", "check")]
        body.append(["[%s](%s.md)" % (t["tool"]["name"], t["tool"]["id"]), code(t.get("version") or "not installed"),
                     str(len(t.get("labs", []))), str(len(runs)), str(len(found))])
    out += _table(["tool", "version", "labs", "runs", "looking or checking commands that ran the canary"], body)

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
    live = _live_labs(rows)
    out += ["## Looking and checking commands that stayed inert (%d)" % len(ins), "",
            "\"Plant live\" says whether another command in the same lab did run the canary. Where it says no,",
            "the lab relies on a message the tool prints or on a paired lab; see the lab.", "",
            "<details><summary>show</summary>", ""]
    out += _table(["tool", "command", "what was in the directory", "arrives by", "plant live", "note"],
                  [[r["tool_name"], code(r["command"]), _link(r), r["arrives"],
                    "yes" if (r["tool"], r["lab"]) in live else "no",
                    cell(r.get("note", "")) + (" (printed the recorded message)" if r.get("matched") else "")]
                   for r in ins])
    out += ["</details>", ""]

    held, failed = recipes(rows)
    out += ['## <a id="mitigations-that-held"></a>Mitigations that held (%d)' % len(held), "",
            "A mitigation is a switch, variable or habit tried in a lab whose plant made at least one command",
            "run the canary. \"Held\" means the canary did not run with it. In a few rows the same command is",
            "quiet without the switch as well; the lab's page shows both. The exit column matters: some of",
            "these hold because the tool refuses to go on, which is a fine outcome but not the same as",
            "working normally.", ""]
    out += _table(["tool", "mitigation", "tested as", "exit", "against"],
                  [[r["tool_name"], cell(r["recipe"]), code(r["command"]),
                    "" if r.get("exit") is None else str(r["exit"]), _link(r)] for r in held])
    out += ['## <a id="mitigations-that-did-not-hold"></a>Mitigations that did not hold (%d)' % len(failed), "",
            "Tested because someone might reasonably expect them to work.", ""]
    out += _table(["tool", "mitigation", "tested as", "against", "note"],
                  [[r["tool_name"], cell(r["recipe"]), code(r["command"]), _link(r), cell(r.get("note", ""))]
                   for r in failed])

    vac = recipes_untested(rows)
    if vac:
        out += ["## Switches tried where nothing fired without them (%d)" % len(vac), "",
                "Not counted above: in these labs no ordinary run ran the canary, so the switch had nothing to stop.", "",
                "<details><summary>show</summary>", ""]
        out += _table(["tool", "switch", "tested as", "lab"],
                      [[r["tool_name"], cell(r["recipe"]), code(r["command"]), _link(r)] for r in vac])
        out += ["</details>", ""]

    out += ["## What each tool looks for in an empty directory", "",
            "From the `strace` probes. \"Up to `/`\" means the tool checked every parent directory without a gap,",
            "including `/tmp` and `/`, for that name. %d tools did that for at least one name." % h["root_tools"], ""]
    body = []
    for t in tools:
        names = _probe_summary(t)
        if not any(p.get("status") == "ok" for p in t.get("probes", [])):
            continue
        root = sorted(n for n, v in names.items() if v["reach"] == "root")
        home = sorted(n for n, v in names.items() if v["reach"] == "home")
        here = sorted(n for n, v in names.items() if v["reach"] not in ("root", "home"))
        show = lambda xs: (", ".join(code(x) for x in xs[:8]) + (" … (%d)" % len(xs) if len(xs) > 8 else "")) or "–"  # noqa: E731
        body.append(["[%s](%s.md)" % (t["tool"]["name"], t["tool"]["id"]), show(root), show(home), show(here)])
    out += _table(["tool", "searched for in every parent up to `/`", "in every parent up to the home directory",
                   "this directory, a few levels, or one fixed place"], body)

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
