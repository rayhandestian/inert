"""The hand-written documents must agree with the generated results.

Links have to resolve (files and anchors), and the numbers quoted in the
README have to be the numbers in docs/results/runs.json.
"""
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


MARKED = {
    "README.md": {"NUMBERS_INTRO", "NUMBERS_BODY", "ROOT_TOOLS", "NUMBERS_MITIGATIONS", "AUDIT_COUNT"},
    "docs/METHOD.md": {"AUDIT_COUNT"},
}


@pytest.mark.parametrize("doc", sorted(MARKED))
def test_the_generated_numbers_in_the_documents_are_current(doc):
    from inert.report import document_numbers, fill_numbers
    values = document_numbers(os.path.join(ROOT, "results", "reference"))
    with open(os.path.join(ROOT, doc), encoding="utf-8") as fh:
        text = fh.read()
    assert set(re.findall(r"<!--n:([A-Z_]+)-->", text)) == MARKED[doc]
    assert fill_numbers(text, values) == text, (
        "%s is out of date; run: python3 -m inert report results/reference --out docs/results "
        "--fill README.md docs/METHOD.md" % doc)


def test_no_number_is_quoted_from_the_results_outside_a_marked_span():
    """The counts that change with every pass must not also be typed by hand somewhere."""
    from inert.report import collect, headline
    h = headline(collect(os.path.join(ROOT, "results", "reference")))
    risky = {format(h["runs"], ","), str(h["runs"]), str(h["look"]), str(h["look_fired"]), str(h["mitigations"])}
    for doc in DOCS:
        with open(os.path.join(ROOT, doc), encoding="utf-8") as fh:
            text = re.sub(r"<!--n:[A-Z_]+-->.*?<!--/n-->", "", fh.read(), flags=re.S)
        found = sorted(n for n in risky if re.search(r"(?<![\w.#-])%s(?![\w.-])" % re.escape(n), text))
        assert found == [], "%s quotes %s by hand" % (doc, found)


def _short_version_rows():
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
        text = fh.read()
    table = text.split("## The short version", 1)[1].split("\n## ", 1)[0]
    rows = []
    for line in table.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 3 or cells[0] in ("You type", "---"):
            continue
        typed = re.findall(r"`([^`]+)`", cells[0])
        for verdict, tool, lab in re.findall(r"\[(yes|no)\]\(docs/results/([\w-]+)\.md#([\w-]+)\)", cells[2]):
            rows.append((typed, verdict, tool, lab))
    return rows


def test_every_linked_row_of_the_short_version_is_what_the_results_say():
    import json
    with open(os.path.join(ROOT, "docs", "results", "runs.json"), encoding="utf-8") as fh:
        runs = json.load(fh)
    rows = _short_version_rows()
    assert len(rows) >= 20
    # Yarn 4 was installed beside Yarn 1 under its own name on the measuring
    # machine (labs/yarn-berry.toml says how); the README calls both `yarn`.
    local_names = {"yarn-berry": ("yarn-berry ", "yarn ")}
    problems = []
    for typed, verdict, tool, lab in rows:
        was, now = local_names.get(tool, ("", ""))
        mine = [r for r in runs if r["tool"] == tool and r["lab"] == lab and r["arrives"] == "clone"
                and r["intent"] in ("inspect", "check") and not r.get("recipe")
                and not r.get("note", "").startswith("control")
                and any(r["command"].replace(was, now, 1).startswith(t.strip()) or t in r["command"] for t in typed)]
        if not mine:
            problems.append("%s#%s: no looking run from a clone matches %r" % (tool, lab, typed))
        elif verdict == "yes" and not any(r["verdict"] == "fires" for r in mine):
            problems.append("%s#%s: README says yes, nothing fired for %r" % (tool, lab, typed))
        elif verdict == "no" and any(r["verdict"] == "fires" for r in mine):
            problems.append("%s#%s: README says no, something fired for %r" % (tool, lab, typed))
    assert problems == []
