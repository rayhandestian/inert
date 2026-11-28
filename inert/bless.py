"""Write measured verdicts back into a lab file.

TOML has no writer in the standard library and a round trip would lose the
comments, so this edits the text: after the ``intent =`` line of every
``[[lab.run]]`` that has no ``expect =`` yet, it adds one.
"""
from __future__ import annotations

import re

_ID = re.compile(r'^\s*id\s*=\s*"([^"]*)"')
_HEADER = re.compile(r"^\s*\[\[?([A-Za-z0-9_.\"-]+)\]?\]")


def bless_text(text: str, verdicts: dict) -> tuple:
    """Return (new_text, number_of_lines_added). ``verdicts`` maps (lab id, run id) to a verdict."""
    lines = text.split("\n")
    # First pass: find each run block and what it already has.
    blocks = []       # dicts: lab, run, intent_line, has_expect
    section, lab, cur = None, None, None
    for i, line in enumerate(lines):
        h = _HEADER.match(line)
        if h:
            section = h.group(1)
            cur = None
            if section == "lab.run":
                cur = {"lab": lab, "run": None, "intent_line": None, "has_expect": False}
                blocks.append(cur)
            continue
        m = _ID.match(line)
        if m and section == "lab":
            lab = m.group(1)
            for b in blocks:            # runs can only follow their lab's id line
                pass
        if cur is not None:
            if m and cur["run"] is None:
                cur["run"] = m.group(1)
            elif re.match(r"^\s*intent\s*=", line):
                cur["intent_line"] = i
            elif re.match(r"^\s*expect\s*=", line):
                cur["has_expect"] = True
    added = 0
    for b in sorted(blocks, key=lambda b: -(b["intent_line"] or 0)):
        v = verdicts.get((b["lab"], b["run"]))
        if v and not b["has_expect"] and b["intent_line"] is not None:
            indent = re.match(r"^\s*", lines[b["intent_line"]]).group(0)
            lines.insert(b["intent_line"] + 1, '%sexpect = "%s"' % (indent, v))
            added += 1
    return "\n".join(lines), added
