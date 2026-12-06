#!/usr/bin/env python3
"""Count what a prompt gave the model a chance to know. Standard library only.

    (from prompting/)  python3 tools/prompt_audit.py prompt.txt
                       python3 tools/prompt_audit.py --json prompt.txt

This does not judge quality; nobody can do that without the task's answer key.
It counts the eight template blocks, flags the signals that the research says
matter (a length budget, a reader, a place to admit uncertainty), and reports
an input-size reading. Exit code is 0 always; this is a reader, not a gate.
"""

import json
import os
import re
import sys

BLOCKS = ["role", "context", "task", "rules", "examples", "output", "checks", "ask-me", "brief"]
MIN_FOR_STANDARD = 60          # below this a prompt is a bare request, tier 0
STANDARD_BAND = (150, 400)      # the template's own claim about tier 1
TIER0_WORDS = (25, 70)          # task + output only
TIER2_WORDS = (120, 1200)       # a T1 prompt carrying a checks or ask-me block enters the
                                # instrumented tier once it is past the T0 band; 120 is that gate
EXPECTED = {"T0": ["task", "output"], "T1": ["role", "context", "task", "rules", "examples", "output"],
            "T2": BLOCKS, "untagged": BLOCKS}


def find_block(text, name):
    m = re.search(r"<%s>(.*?)</%s>" % (re.escape(name), re.escape(name)), text, re.S | re.I)
    return m.group(1).strip() if m else None


def words(s):
    return len(re.findall(r"\b[\w'-]+\b", s)) if s else 0


def sentences(s):
    return [x for x in re.split(r"(?<=[.!?])\s+", s.strip()) if x] if s else []


def audit(text):
    found = {}
    for b in BLOCKS:
        body = find_block(text, b)
        found[b] = {"present": body is not None, "words": words(body or "")}

    total = words(text)
    has = {k for k, v in found.items() if v["present"]}
    present = [k for k in BLOCKS if k in has]

    tier = "T1"
    if "task" not in has:
        tier = "untagged"
    elif total <= TIER0_WORDS[1] and not (has & {"context", "rules"}):
        tier = "T0"
    elif total >= TIER2_WORDS[0]:
        tier = "T2"
    elif total > TIER0_WORDS[1] and len(has & {"checks", "ask-me"}) > 0 and total >= 200:
        tier = "T2"

    out = (find_block(text, "output") or "")
    task = (find_block(text, "task") or "")
    ctx = (find_block(text, "context") or "")
    signals = {
        "has_budget_in_output": bool(re.search(r"\b(under|at most|max|fewer than|no more than|<=?)\b[^.]{0,20}\d", out, re.I)
                                    or re.search(r"\b\d+\s*(words?|sentences?|bullets?|paragraphs?|lines?)\b", out, re.I)),
        "has_reader": bool(re.search(r"\b(reader|audience|for a|for an|who)\b", (find_block(text, "role") or "") + ctx, re.I)),
        "has_uncertainty_slot": bool(re.search(r"\b(could not verify|unable to verify|uncertain|uncertainty|not sure|unverified|assumption)\b",
                                              text, re.I)),
        "has_specific_facts": bool(re.search(r"\b(20\d\d|\d+%|\$\d+|\d{2,})\b", ctx)),
        "task_sentences": len(sentences(task)),
        "imperatives_in_task": len(re.findall(r"^(?:[A-Z][a-z]+)", task, re.M)),
        "polite_filler_words": words(" ".join(re.findall(r"\b(please|kindly|if you (?:don't )?mind|thank you|thanks|I would like to|I'd like to|could you)\b", text, re.I))),
    }
    if tier == "T0":
        band_ok = TIER0_WORDS[0] <= total <= TIER0_WORDS[1]
    elif tier == "T1":
        band_ok = STANDARD_BAND[0] <= total <= STANDARD_BAND[1]
    elif tier == "T2":
        band_ok = TIER2_WORDS[0] <= total <= TIER2_WORDS[1]
    else:
        band_ok = None

    advice = []
    if tier in ("T0", "untagged") and total < MIN_FOR_STANDARD:
        advice.append("No reader and no output shape. If this answer will be kept, add <role> and <output>: about %d words buys the fit." % (STANDARD_BAND[0] - total))
    if "output" not in has:
        advice.append("No <output>. The model will choose the shape, and the shape is what you will spend the most time fixing.")
    elif not signals["has_budget_in_output"]:
        advice.append("No length budget in <output>. 'Short' is not a budget; a number is.")
    if "context" not in has:
        advice.append("No <context>. If the answer has a reader, a situation or a constraint, they live here.")
    if signals["polite_filler_words"]:
        advice.append("%d politeness filler tokens. No measured effect on output quality; measured effect on the bill." % signals["polite_filler_words"])
    if tier == "T2" and not signals["has_uncertainty_slot"]:
        advice.append("Agent tier with no place to report what it could not verify. It will report it as if it had.")
    if band_ok is False:
        advice.append("Word count %d is outside the %s band (%d-%d) this repository claims for that tier." % (total, tier, *(TIER2_WORDS if tier == "T2" else STANDARD_BAND if tier == "T1" else TIER0_WORDS)))

    return {
        "words": total,
        "tier": tier,
        "blocks": found,
        "efficiency_reading": round(min(1.0, (len(present) / EXPECTED.get(tier, BLOCKS).__len__()) * 0.5 + (0.5 if band_ok else 0.0)), 3),
        "signals": signals,
        "advice": advice,
    }


def main(argv):
    as_json = "--json" in argv
    paths = [a for a in argv if not a.startswith("--")]
    if not paths:
        sys.exit("usage: prompt_audit.py [--json] prompt.txt ...")
    rc = 0
    results = {}
    for p in paths:
        if not os.path.exists(p):
            print("%s: not found" % p, file=sys.stderr)
            rc = 2
            continue
        with open(p, encoding="utf-8") as fh:
            r = audit(fh.read())
        results[p] = r
        if as_json:
            continue
        expected = EXPECTED.get(r["tier"], BLOCKS)
        have = sum(1 for b in expected if r["blocks"][b]["present"])
        print("%s" % p)
        print("  %d words, tier %s, %d/%d blocks for that tier (efficiency reading %.2f)" % (
            r["words"], r["tier"], have, len(expected), r["efficiency_reading"]))
        missing = [k for k, v in r["blocks"].items() if not v["present"]]
        if missing:
            print("  missing: %s" % ", ".join(missing))
        for a in r["advice"]:
            print("  - %s" % a)
        print()
    if as_json:
        print(json.dumps(results if len(results) > 1 else next(iter(results.values())), indent=2))
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
