"""The hand-written documents must agree with the generated results.

Links have to resolve (files and anchors), and the numbers quoted in the
README have to be the numbers in docs/results/runs.json.
"""
import json
import os
import re

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = ["README.md", "docs/FIELD-MANUAL.md", "docs/METHOD.md", "docs/MAKING-OF.md", "docs/LABS.md", "skill/SKILL.md"]
LINK = re.compile(r"\]\(([^)\s]+)\)")


def slug(heading):
    s = heading.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s)
    return s.replace(" ", "-")


def anchors(path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    found = set(re.findall(r'<a id="([^"]+)">', text))
    for line in text.splitlines():
        m = re.match(r"^#{1,6}\s+(.*)$", line)
        if m:
            found.add(slug(re.sub(r"<[^>]+>", "", m.group(1))))
    return found


@pytest.mark.parametrize("doc", DOCS)
def test_relative_links_point_at_files_and_anchors_that_exist(doc):
    path = os.path.join(ROOT, doc)
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    problems = []
    for target in LINK.findall(text):
        if re.match(r"^[a-z]+://", target) or target.startswith("mailto:"):
            continue
        file_part, _, frag = target.partition("#")
        dest = path if not file_part else os.path.normpath(os.path.join(os.path.dirname(path), file_part))
        if not os.path.exists(dest):
            problems.append("%s: missing file %s" % (doc, target))
        elif frag and os.path.isfile(dest) and frag not in anchors(dest):
            problems.append("%s: missing anchor %s" % (doc, target))
    assert problems == []


def numbers():
    with open(os.path.join(ROOT, "docs/results/runs.json")) as fh:
        rows = json.load(fh)
    measured = [r for r in rows if "verdict" in r]
    plain = [r for r in measured if "recipe" not in r and not r.get("note", "").lower().startswith("control")]
    rec = [r for r in measured if "recipe" in r]

    def of(intent):
        return [r for r in plain if r["intent"] == intent]

    fired = lambda rs: [r for r in rs if r["verdict"] == "fires"]   # noqa: E731
    look, check = of("inspect"), of("check")
    tools, labs = set(), 0
    ref = os.path.join(ROOT, "results", "reference")
    for name in os.listdir(ref):
        if name.endswith(".json"):
            with open(os.path.join(ref, name)) as fh:
                doc = json.load(fh)
            if "tool" in doc:
                tools.add(doc["tool"]["id"])
                labs += len(doc.get("labs", []))
    from_clone = {r["tool"] for r in fired(look) + fired(check) if r["arrives"] == "clone"}
    return {
        "tools": len(tools), "labs": labs, "runs": len(measured),
        "look": len(look), "look_fired": len(fired(look)),
        "look_clone": len([r for r in fired(look) if r["arrives"] == "clone"]),
        "check": len(check), "check_fired": len(fired(check)), "tools_clone": len(from_clone),
        "rec": len(rec), "held": len([r for r in rec if r["verdict"] == "inert"]),
        "failed": len([r for r in rec if r["verdict"] == "fires"]),
    }


def test_the_numbers_in_the_readme_are_the_numbers_in_the_results():
    n = numbers()
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
        text = " ".join(fh.read().split())
    expected = [
        "%d tools, %d experiments, %s measured runs" % (n["tools"], n["labs"], format(n["runs"], ",")),
        "Of %d measurements of a command meant for **looking**" % n["look"],
        "the canary ran in %d. In %d of those" % (n["look_fired"], n["look_clone"]),
        "Of %d measurements of a command for **checking**" % n["check"],
        "it ran in %d. %d of the %d tools" % (n["check_fired"], n["tools_clone"], n["tools"]),
        "%d were tested; %d held and %d did not" % (n["rec"], n["held"], n["failed"]),
        "#mitigations-that-held-%d" % n["held"],
    ]
    missing = [e for e in expected if e not in text]
    assert missing == [], "README is out of date; expected to find: %r" % missing
