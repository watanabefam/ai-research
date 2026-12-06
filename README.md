# Prompting for output-to-input ratio

You type little. The model does more work. The answer is better than the one a careful expert would have written, and not merely longer than the one a careless prompt would have produced.

That is the whole target.

## The one-page version

Copy `prompting/TEMPLATE.md`, fill the blocks the task needs, and delete the rest.

```text
ROLE      Who is doing this, and how?              sets the voice and the standard
CONTEXT   What must be true for the answer to be right?
TASK      One imperative sentence. Numbered only when order matters.
RULES     What good looks like. Five at most, only the non-obvious.
EXAMPLES  0-3, each a full input/output pair.
OUTPUT    The shape of the answer: sections, length, format.
CHECKS    What to verify before sending.
ASK-ME    What to ask instead of guessing.
BRIEF     The raw request, verbatim, last.
```

The order is the compression. Rules stated before the reader is known, or context buried after the task, is material the model has to read twice.

## What is here

| File | What it is for |
|---|---|
| `prompting/TEMPLATE.md` | The template, and why each block sits where it does |
| `prompting/START-HERE.md` | Ninety seconds to a filled template, with a before/after you can copy |
| `prompting/VARIANTS.md` | The same blocks for writing, code, research, analysis with data, and agents |
| `prompting/MEASURING.md` | The ratio written down, and how to tell whether a change helped |
| `prompting/OVERNIGHT.md` | Why no prompt finishes a project unattended, and the shape of what does |
| `prompting/evidence/README.md` | Claims with identifiers, what they support, and where the research splits |
| `prompting/tools/prompt_audit.py` | Counts the blocks and the signals; no model, no key |
| `prompting/tools/ab_experiment.py` | Runs the three-arm experiment on your own model |
| `prompting/test/test_template.py` | Keeps this repository's claims about itself true |

## The three tiers

No single prompt suits every model. Anthropic's guidance and the measurement literature agree on the mechanism: larger, newer models do more of the work themselves, so a prompt that rescues a small model can over-constrain a large one.

| Tier | When | Blocks | Words |
|---|---|---|---|
| **T0 Bare** | Small or fast model; a one-off question | `<task>` + `<output>` | 25-70 |
| **T1 Standard** | Default for work you will keep | role, context, task, rules, examples, output | 150-400 |
| **T2 Instrumented** | Agents, loops, anything run more than once | T1 + `<checks>`, `<ask-me>`, evidence, a stop condition | 200-1200 |

## Why this is not another list of tips

Most prompting advice is a list of tricks with no measurement behind it. Two of the most copied tricks never survived a test: threatening the model turned out to be a bet on how it was trained, and assigning it a persona moved factual accuracy by nothing statistically detectable across 162 roles and 2,410 questions.

A rule stays in this repository on one of three grounds. One of Anthropic's current guidance pages states it, a peer-reviewed study measured it, or the mechanism is written plainly enough that you can disagree with it. Where the evidence splits, the template gives both branches and names the starting point.

## Read the template first

Nothing here is a substitute for `prompting/TEMPLATE.md`, and that file is four screens long. If you only open one, open it.

## Licence and provenance

MIT. The research was compiled in December 2026 from Anthropic's public documentation and the papers listed in `evidence/README.md`. Every claim carries an identifier that resolves; two identifiers in the first draft pointed at the wrong paper and were corrected before publication.
