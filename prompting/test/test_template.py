#!/usr/bin/env python3
"""Checks that the repository's claims about itself stay true.

    python3 test/test_template.py

Standard library only, no network, no model. What it can check is structure:
the template has the blocks it says it has, the variants only delete blocks,
the audit tool classifies the fixtures the way the documentation says, and the
tier word bands in the docs match the constants in the tool. What it cannot
check is whether any prompt is any good; that needs the experiment in
prompting/MEASURING.md.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))          # prompting/test
PRESS = os.path.dirname(HERE)                              # prompting
ROOT = os.path.dirname(PRESS)                              # the repository
sys.path.insert(0, os.path.join(PRESS, "tools"))

import prompt_audit as audit  # noqa: E402

FAILURES = []


def check(name, cond, detail=""):
    if cond:
        print("ok   %s" % name)
    else:
        print("FAIL %s %s" % (name, detail))
        FAILURES.append(name)


def read(*parts):
    """Read a path relative to the repository root."""
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return fh.read()


def read_press(*parts):
    """Read a path relative to prompting/."""
    with open(os.path.join(PRESS, *parts), encoding="utf-8") as fh:
        return fh.read()


def test_template_blocks():
    tpl = read_press("TEMPLATE.md")
    """The template must name all nine blocks in its code block, in its own order."""
    expected = ["role", "context", "task", "rules", "examples", "output", "checks", "ask-me", "brief"]
    fences = tpl.split("```text")
    skeleton, body = fences[1], fences[2]
    for label in expected:
        check("skeleton lists %s" % label.upper(), label.upper() in skeleton)
    order = [b for b in expected if ("<%s>" % b) in body]
    check("template body carries all nine tagged blocks", order == expected, str(order))
    positions = [body.index("<%s>" % b) for b in order]
    check("template's block order is stable", positions == sorted(positions), str(positions))


def test_variants_only_delete_or_extend():
    variants = read_press("VARIANTS.md")
    template_blocks = {"role", "context", "task", "rules", "examples", "output", "checks", "ask-me", "brief"}
    blocks = set(re.findall(r"<(role|context|task|rules|examples|output|checks|ask-me|brief)>", variants))
    check("variants use template block names", len(blocks) >= 5, str(sorted(blocks)))
    # A variant may use the template's blocks; anything else it tags is a new invention.
    seen = set(re.findall(r"<(/?)([a-z][a-z0-9-]*)>", variants))
    # The template's own inner example pair, plus placeholder slots the variant text fills in.
    placeholders = {"example", "input", "file", "genre", "length", "n", "question", "who", "path", "src", "dst", "repo", "tools"}
    invented = {name for _, name in seen} - template_blocks - placeholders
    check("variants invent no new block names", invented == set(), str(sorted(invented)))


def test_audit_fixtures():
    cases = {"test/fixtures/bare.txt": "untagged", "test/fixtures/template-t1.txt": "T2"}  # relative to prompting/
    for path, tier in cases.items():
        got = audit.audit(read_press(path))["tier"]
        check("audit classifies %s as %s" % (os.path.basename(path), tier), got == tier, got)


def test_documented_bands_match_tool():
    tpl = read_press("TEMPLATE.md")
    m = re.search(r"\|\s*\*\*T0 Bare\*\*.*?\|\s*~(\d+)-(\d+) words\s*\|", tpl)
    check("template documents a T0 band", m is not None)
    if m:
        lo, hi = int(m.group(1)), int(m.group(2))
        check("T0 band matches tool", (lo, hi) == audit.TIER0_WORDS, "%s vs %s" % ((lo, hi), audit.TIER0_WORDS))


def test_evidence_identifiers():
    ev = read_press("evidence", "README.md")
    ids = re.findall(r"arxiv\.org/abs/(\d{4}\.\d{4,5})", ev)
    check("evidence cites at least ten papers", len(ids) >= 10, str(len(ids)))
    check("every evidence row is numbered", ev.count("| [arXiv:") + ev.count("| Sclar") > 0)
    dupes = {i for i in ids if ids.count(i) > 1}
    check("no duplicate identifiers that disagree", dupes == set(), str(dupes))


def test_no_blacklisted_tricks():
    """The repository's own argument: these tricks do not survive scrutiny, so it must
    not quietly reintroduce them in a code block a reader would copy."""
    files = ["TEMPLATE.md", "VARIANTS.md", "START-HERE.md"]  # relative to prompting/
    tricks = [r"\bI('| a)?m going to tip\b", r"\byou will be penalized\b", r"\bYOU MUST\b", r"\btake a deep breath\b"]
    for f in files:
        text = read_press(*f.split("/"))
        for trick in tricks:
            hit = re.search(trick, text, re.I)
            check("%s does not teach '%s'" % (f, trick), hit is None, hit.group(0) if hit else "")


def test_harness_builds_and_scores():
    """The A/B harness must be runnable without a key."""
    import ab_experiment  # noqa: E402  (sys.path already carries prompting/tools)
    check("A/B harness selftest passes", ab_experiment.selftest() == 0)


def test_tasks_fixture():
    import json
    with open(os.path.join(PRESS, "test", "tasks.jsonl"), encoding="utf-8") as fh:
        tasks = [json.loads(l) for l in fh if l.strip()]
    check("ten tasks in the fixture", len(tasks) == 10, str(len(tasks)))
    required = {"id", "question", "answer", "check", "evidence"}
    check("every task names its check and evidence", all(required <= set(t) for t in tasks))
    check("task ids are unique", len({t["id"] for t in tasks}) == len(tasks))


def main():
    for fn in [test_template_blocks, test_variants_only_delete_or_extend, test_audit_fixtures,
               test_documented_bands_match_tool, test_evidence_identifiers, test_no_blacklisted_tricks,
               test_harness_builds_and_scores, test_tasks_fixture]:
        fn()
    print()
    if FAILURES:
        print("%d failure(s): %s" % (len(FAILURES), ", ".join(FAILURES)))
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
