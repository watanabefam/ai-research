#!/usr/bin/env python3
"""Run the arms of the template experiment on your own model.

    export OPENAI_API_KEY=...            # or point --base-url at any
    (from prompting/)  python3 tools/ab_experiment.py --model gpt-4.1-mini --limit 10 --out results.json

Three arms, same tasks, same scoring:

  bare        the task and the output shape only
  structured  the template's blocks
  evidence    the template plus a short evidence pack

Records, per arm and task: the answer, its character count, the token usage the
provider reports, and whether a checker (exact match, or contains) passed.
Reports mean accuracy, mean output characters, tokens, and the spread.

This harness has been reviewed but not run in the environment where the
documentation was written: there was no key and no local model. The first run
is therefore an experiment, not a demonstration, which is the point.
"""

import argparse
import json
import os
import statistics
import sys
import urllib.error
import urllib.request

TEMPLATE = """<role>
  You are answering a factual question for an editor who will check any claim you make.
</role>

<context>
  The answer will be checked against <reference> verbatim.
</context>

<task>
  {question}
</task>

<rules>
  - Answer in the units asked for.
  - Do not explain beyond the answer.
</rules>

<output>
  The answer alone, on one line, then a second line beginning "confidence:" and a
  number from 1 to 5.
</output>

<brief>
  {question}
</brief>"""

EVIDENCE = """<evidence>
  - {fact}
</evidence>
"""

BARE = """{question}

Answer on one line, then a second line beginning "confidence:" and a number from 1 to 5."""


def build(arm, task):
    q = task["question"]
    if arm == "bare":
        return BARE.format(question=q)
    if arm == "structured":
        return TEMPLATE.format(question=q)
    fact = task.get("evidence") or "No reference was supplied for this question."
    body = TEMPLATE.format(question=q)
    return body.replace("<context>", "<context>\n" + EVIDENCE.format(fact=fact) + "  ", 1)


def call(base_url, key, model, prompt, temperature, max_tokens):
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
        "max_completion_tokens": max_tokens,
    }
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer %s" % key},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.load(resp)
    text = (data.get("choices") or [{}])[0].get("message", {}).get("content") or ""
    usage = data.get("usage") or {}
    return text, usage


def first_line(answer):
    return answer.strip().splitlines()[0].strip() if answer.strip() else ""


def score(kind, answer, reference):
    if kind == "exact":
        return int(first_line(answer).lower() == reference.strip().lower())
    if kind == "contains":
        return int(reference.strip().lower() in answer.lower())
    if kind == "number":
        import re as _re
        nums = _re.findall(r"-?\d+(?:\.\d+)?", first_line(answer))
        return int(bool(nums) and nums[0].replace(".0", "") == reference.strip().replace(".0", ""))
    return 0


ARMS = ["bare", "structured", "evidence"]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url", default=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"))
    ap.add_argument("--api-key-env", default="OPENAI_API_KEY")
    ap.add_argument("--tasks", default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                                   "test", "tasks.jsonl"))
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--max-tokens", type=int, default=300)
    ap.add_argument("--out", default="results.json")
    args = ap.parse_args(argv)

    key = os.environ.get(args.api_key_env)
    if not key:
        sys.exit("set %s (or pass --api-key-env for a local server's dummy key)" % args.api_key_env)

    rows = []
    with open(args.tasks, encoding="utf-8") as fh:
        tasks = [json.loads(l) for l in fh if l.strip()][: args.limit]

    for task in tasks:
        for arm in ARMS:
            prompt = build(arm, task)
            try:
                answer, usage = call(args.base_url, key, args.model, prompt, args.temperature, args.max_tokens)
            except (urllib.error.HTTPError, urllib.error.URLError) as exc:
                print("  ! %s / %s: %s" % (task["id"], arm, exc), file=sys.stderr)
                answer, usage = "", {}
            rows.append({
                "task": task["id"],
                "arm": arm,
                "prompt_chars": len(prompt),
                "answer": answer,
                "answer_chars": len(answer),
                "input_tokens": (usage.get("prompt_tokens") or usage.get("input_tokens") or 0),
                "output_tokens": (usage.get("completion_tokens") or usage.get("output_tokens") or 0),
                "correct": score(task.get("check", "exact"), answer, task.get("answer", "")),
            })
            print("%-10s %-10s %s %5d in %5d out %s" % (
                task["id"], arm, "ok " if rows[-1]["correct"] else "no ", rows[-1]["input_tokens"],
                rows[-1]["output_tokens"], first_line(answer)[:60]))

    summary = {}
    for arm in ARMS:
        arm_rows = [r for r in rows if r["arm"] == arm]
        if not arm_rows:
            continue
        summary[arm] = {
            "n": len(arm_rows),
            "accuracy": round(statistics.mean(r["correct"] for r in arm_rows), 3),
            "mean_answer_chars": round(statistics.mean(r["answer_chars"] for r in arm_rows), 1),
            "mean_input_tokens": round(statistics.mean(r["input_tokens"] for r in arm_rows), 1),
            "mean_output_tokens": round(statistics.mean(r["output_tokens"] for r in arm_rows), 1),
        }
        scored = [r["correct"] for r in arm_rows]
        summary[arm]["accuracy_spread"] = (max(scored) - min(scored)) if len(set(scored)) > 1 else 0

    result = {"model": args.model, "temperature": args.temperature, "summary": summary, "rows": rows}
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)

    print()
    print("%-12s %4s %8s %10s %10s %10s" % ("arm", "n", "accuracy", "chars out", "tok in", "tok out"))
    for arm, s in summary.items():
        print("%-12s %4d %8.3f %10.1f %10.1f %10.1f" % (
            arm, s["n"], s["accuracy"], s["mean_answer_chars"], s["mean_input_tokens"], s["mean_output_tokens"]))
    print()
    print("Read the ratio, not one column: an arm is better only when accuracy rises")
    print("by more than its output grows, at the token cost recorded above.")
    print("wrote %s" % args.out)
    return 0


def selftest():
    """Exercise prompt building and scoring without a model, so the harness can be
    checked in CI and by a reader with no key."""
    task = {"id": "x", "question": "What is 2+2?", "answer": "4", "check": "number",
            "evidence": "Two plus two is four."}
    bare = build("bare", task)
    structured = build("structured", task)
    evidence = build("evidence", task)
    assert task["question"] in bare and "<task>" not in bare
    for block in ("<task>", "<rules>", "<output>"):
        assert block in structured, block
    assert "Two plus two is four." in evidence and "<context>" in evidence
    assert len(evidence) > len(structured) > len(bare)
    assert score("number", "4\nconfidence: 5", "4") == 1
    assert score("number", "4.0", "4") == 1
    assert score("number", "five", "4") == 0
    assert score("contains", "It was George Eliot.", "George Eliot") == 1
    assert score("exact", "K\nconfidence: 3", "K") == 1
    assert score("exact", "k", "K") == 1
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        print("harness selftest passed")
        sys.exit(selftest())
    sys.exit(main(sys.argv[1:]))
