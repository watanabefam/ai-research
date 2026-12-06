# Start here

You have a request in your head and a blank prompt box. This page takes the request to a filled template in four steps, without reading anything else.

## The 90-second version

**1. Write the request down, in your normal words.** Do not polish it. It goes in `<brief>` and it is the last line of the prompt.

**2. Make one decision about the tier.**

| Your situation | Tier | Words to fill |
|---|---|---|
| One-off question, answer will not be kept | **T0** | `<task>`, `<output>` |
| Work you will keep, read, or share | **T1** | All eight blocks |
| An agent, a loop, a task you will run again next week | **T2** | T1 plus evidence and a stop condition |

**3. Fill the blocks you kept, in the template's order.** Skip nothing silently: if a block stays empty, delete it.

**4. Re-read `<task>` and `<output>` only.** If those two lines alone would produce the right answer, the prompt is probably complete. If not, the missing information is in `<context>`.

## A worked example, side by side

The request: *"explain what quantum entanglement is for a smart 14-year-old"*.

### Before: the prompt most people send (14 words)

```text
Write me a short explanation of what quantum entanglement is, for a smart 14-year-old.
```

There is a task, a length, and a reader of sorts. What is missing is which part of entanglement confuses this teenager, what they already know, and what "short" is supposed to cost. A small model answers with an encyclopedia paragraph; a large model answers with three paragraphs of "spooky action" that the reader has already seen and already distrusts.

### After: T1 (about 130 words)

```text
<role>
  You are a physicist writing for a 14-year-old who reads science news and stops reading
  anything that talks down to them.
</role>

<context>
  - They know the words "spooky action at a distance" and suspect it is a dodge.
  - They have not seen probability ever used formally.
  - The reader must be able to repeat the example at dinner tonight.
</context>

<task>
  Explain what quantum entanglement is, in one definition and three short paragraphs.
</task>

<rules>
  - No dice, no coins: the second analogy is spent.
  - If a popular explanation is misleading, say so in one clause and move on.
</rules>

<output>
  1. One-sentence definition.
  2. Three short paragraphs: what is correlated, why it surprised physicists, what it does not let you do.
  3. Under 250 words. Plain prose, no bullet points.
</output>

<checks>
  Would a physicist wince at this? Rewrite the sentence they wince at.
</checks>

<ask-me>
  State any assumption you make about the reader in one line.
</ask-me>

<brief>
  Write me a short explanation of what quantum entanglement is, for a smart 14-year-old.
</brief>
```

Three times the words, and the words are doing different jobs. The first prompt hoped the model would find the right "quantum entanglement" answer in its training set. The second says what is not wanted (dice, coins), what is (a physics-aware reader), what the answer must be able to support (a dinner-table retelling), and what "short" costs (250 words).

## T0, for when 130 words is too many

```text
<task>Explain quantum entanglement to a smart 14-year-old, in one definition and three short paragraphs, under 250 words, no dice or coin analogies.</task>
<output>Definition, then what is correlated, then what it does not let you do.</output>
```

That is 38 words and it will beat the 14-word version on every model worth prompting. T1 beats it mostly where the *reader* matters (tone, vocabulary, what not to repeat). That is the honest split: structure buys completeness, and the role and context blocks buy fit.

## The five lines worth memorising

1. **Say what you want, not what you don't.** "Use the 2024 figures" beats "don't use old figures", which names the old figures and rewards the model for avoiding them.
2. **Give the shape, not the feeling.** "Three sections, the middle one under 100 words" beats "be thorough but concise".
3. **Name the reader.** "Someone who has to approve this on Thursday" is a constraint; "an expert" is a costume.
4. **State your uncertainty to the model, not to yourself.** "I think the deadline is the 14th but check" is the best sentence in most prompts.
5. **One revision, measured.** Ask the model what is weakest about its answer and to fix only that. Keep the revision only if it is actually better.

## If the model gets it wrong

Do not rewrite the whole prompt. Change one block per attempt, and note which one you changed. Nine prompts in ten that fail are missing one of these four, in this order of likelihood:

| Symptom | Likely missing block | The fix |
|---|---|---|
| The answer is right for a different problem | `<context>` | Add one line on the actual situation, dated. |
| The answer is long but the answer is in paragraph five | `<output>` | Say which sentence the answer is, and where it goes. |
| The answer ignores an obvious requirement | `<rules>` | Make the requirement explicit. It was not obvious to the model. |
| The answer confidently invented a number or a citation | `<checks>` | Ask it to mark what it could not verify, and to cite. |

The order is by how often the block is missing, not by how elegant it looks. `<context>` is the block people skip, and it is the one the model cannot recover from without asking, which is the only reason `<ask-me>` exists.
