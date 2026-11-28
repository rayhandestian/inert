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


def test_the_numbers_in_the_readme_are_the_numbers_in_the_results():
    from inert.report import collect, headline, readme_sentences
    expected = readme_sentences(headline(collect(os.path.join(ROOT, "results", "reference"))))
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
        text = " ".join(fh.read().split())
    missing = [k for k, sentence in expected.items() if " ".join(sentence.split()) not in text]
    assert missing == [], "README is out of date for: %r (expected %r)" % (
        missing, {k: expected[k] for k in missing})


def test_no_unfilled_placeholders_are_left_in_the_documents():
    for doc in DOCS:
        with open(os.path.join(ROOT, doc), encoding="utf-8") as fh:
            text = fh.read()
        for marker in ("NUMBERS_INTRO", "NUMBERS_BODY", "ROOT_TOOLS", "NUMBERS_MITIGATIONS", "MITIGATIONS_ANCHOR"):
            assert marker not in text, "%s still contains %s" % (doc, marker)


def test_the_audit_difference_count_in_the_documents_matches_the_recorded_audit():
    with open(os.path.join(ROOT, "results", "reference", "audit-git.txt"), encoding="utf-8") as fh:
        m = re.search(r"differs from the reference verdicts \((\d+)\)", fh.read())
    assert m, "the recorded audit has no list of differences"
    want = "change %s of the Git verdicts" % m.group(1)
    for doc in ("README.md", "docs/METHOD.md"):
        with open(os.path.join(ROOT, doc), encoding="utf-8") as fh:
            text = " ".join(fh.read().split())
        assert want in text, "%s should say %r" % (doc, want)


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
