# Measuring

A prompt change is a claim, and most claims about prompts are made without a measurement. This page is the measurement: three free checks you can run in a minute, and one experiment that anyone with an API key can run in an afternoon.

## The ratio, written down

```text
             quality        output delivered to the task      your share of the credit
ratio  =  -----------  x  ------------------------------  x  ------------------------
             cost           input spent reaching it              an agent's share
```

Plainly: a prompt is good when the model's answer clears a bar you would have paid a person to clear, the output has as little in it as can still clear the bar, and the input is the smallest set of tokens that makes the bar reachable. Every variable here has a cheaper version that is not the same thing:

| Something you could optimise | Why it is not the ratio |
|---|---|
| Output **length** | Short and wrong scores worse than long and right. Brevity with a correctness floor is the objective. |
| Input **length** | A short prompt that omits the reader produces a generic answer, which is more expensive than the words would have been. |
| Output **precision** | The tools are cheap; the review is not. But precision changes what the reader must discard. |
| **Latency** | A correlate of cost, not of value. A slow prompt that gets a correct answer first time is cheaper. |

The evidence for each direction is in `evidence/README.md`, under this folder. The short version: the *brevity with a floor* term is the one most often skipped by practitioners and most clearly measured in the research.

## Three free checks, no model required

```bash
cd prompting
python3 tools/prompt_audit.py my-prompt.txt          # the blocks, the tier, the signals
python3 tools/prompt_audit.py my-prompt.txt --json   # the same, for a script
```

The script counts rather than judges. It does not know whether your answer was good; it knows whether the prompt gave the model a chance.

| Signal | What it catches | What it cannot catch |
|---|---|---|
| A block is empty | The requirement you forgot to state | Whether the requirement mattered |
| Words per block | Padding: role sentences that do not change the answer | Padding that changes the answer |
| Task sentence count | More than one imperative in the task (order and requirements tangled) | A task that is one sentence but two jobs |
| A number in `<output>` | An output block that says "concise" or "brief" and therefore specifies nothing | A limit that is too generous |
| A "what would change this" line in analysis | The summary you will read and still not act on | An analysis with the right line and the wrong data |

Measure before and after an edit. The difference is the edit's cost.

## One experiment you can run on your own model

The repository ships a harness, `tools/ab_experiment.py`, for the experiment the literature keeps repeating: one task, one scoring rule, three prompt shapes. Point it at a model you use, once. It will tell you more about that model than any article, including this one.

```bash
# export your provider's key; the harness is provider-agnostic (OpenAI-compatible)
cd prompting
python3 tools/ab_experiment.py --model gpt-4.1-mini --limit 20 --out results.json
```

The design, and why each choice is made:

1. **Held-out tasks.** Use tasks the prompt author never saw. A prompt tuned on the examples it will be scored on is a memorisation, and prompt-tuning test sets have been shown to be exactly this.
2. **Three arms, not two.** *Bare*: task only. *Structured*: the template's eight blocks. *Structured + evidence pack*: the template plus supporting claims. Three points tell you whether the evidence pack is worth its tokens for your model; two tell you nothing about the block you are considering adding.
3. **Accuracy and output length, recorded separately.** The ratio falls apart if you only record one. An arm that is more accurate *and* longer by more than the accuracy gain is a worse trade, not a better one.
4. **Cost in tokens, counted by the provider, not estimated.** Estimates are optimistic by 20-30% on prose.
5. **Report the spread, not the mean.** Prompt-format sensitivity studies found spread of up to 76 accuracy points across *meaning-preserving* format changes. A mean that hides that spread is a mean hiding the thing you were measuring.

## Three ways people fool themselves

1. **The single run.** One sample per task measures the temperature, not the prompt. Sample 3-5 times, or set the temperature to 0 and report it in the caption.
2. **Tuning on the test set.** If you changed the prompt to fix task 12, task 12 is no longer evidence. Keep a never-touched set.
3. **The improving revision that deleted the point.** A revision that raises a register score by removing the claim you needed is a failed revision. This is measured, not hypothetical: in a recorded set of revisions, six of six deletions were accepted by a score-only gate until a content guard was added. Gate on both, always.

## Reading a result

- **Accuracy up, length up by less than the gain is worth:** keep the arm.
- **Accuracy flat, length up:** the added block is decoration. Delete it. This is the common outcome of adding a rules block to a model that already follows the rules.
- **Accuracy up, length up a lot:** the arm finds the answer, then explains it twice. Tighten `<output>`.
- **Spread up, mean flat:** you have changed the variance, not the skill. On something you will run 100 times, variance is the thing that hurts; on one run, it is not.
