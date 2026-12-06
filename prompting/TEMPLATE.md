# The template

Eight blocks. Every one of them changes the answer. If a block is empty for your task, delete it and say so in one line, so the next person knows it was a decision and not an oversight.

```text
ROLE      Who is doing this, and how?              --sets the voice and the standard
CONTEXT   What must be true for the answer to be right?
TASK      One imperative sentence. Numbered only when order matters.
RULES     What good looks like. Five at most, only the non-obvious.
EXAMPLES  0-3, each a full input/output pair.
OUTPUT    The shape of the answer: sections, length, format.
CHECKS    What to verify before sending. Start with "proved it" or "not provable".
ASK-ME    What to ask instead of guessing.
BRIEF     The raw request, verbatim, last.
```

```text
<role>
  You are a <job> writing for <reader>. <One line on register.>
</role>

<context>
  - What the reader already knows, and what they must not be told again.
  - The facts the answer must respect, with sources named.
  - Anything you are unsure about, marked as such.
</context>

<task>
  <One sentence, imperative, specific. Name the deliverable.>
</task>

<rules>
  - <Non-obvious requirement that changes the output.>
  - ...
</rules>

<examples>
  <example>
    <input>...</input>
    <output>...</output>
  </example>
</examples>

<output>
  <What to produce: sections in order, length budget, format.>
  <Name the one sentence that would make this answer worth reading.>
</output>

<checks>
  Before sending: re-read the answer against <output> and <rules>.
  Anything you could not verify, say so in one line.
  If you had to guess, name the guess.
</checks>

<ask-me>
  If a missing decision would change the work materially, ask one
  question and stop. Otherwise state the assumption you made and continue.
</ask-me>

<brief>
  <Paste the raw request, verbatim, last.>
</brief>
```

## Why this order

1. **The brief goes last.** Put it first and the model anchors on your wording; put it last and it reads as the thing being served by the blocks above it. It is also the easiest line to forget to update, so give it the position of a last-minute addition rather than the position of the author.
2. **Context precedes the task.** The task is easier to obey when the reader and the material are already in view. This is one reading pass instead of two.
3. **Rules sit under the task**, where they will be re-read immediately after the request.
4. **Output before checks.** Checks are a job you give the model, and it can only do the job if it knows what the finished product looks like.

## The rules that apply to the template itself

- **Delete before you add.** Every block you leave empty is tokens the model spends finding out that the block is empty. An empty `<examples>` tag cost you four words and bought one hesitation.
- **One requirement per line.** A line that carries two requirements is followed for the first one.
- **State the shape of the answer, not the number of words.** "Three sections, the second under 100 words" is obeyed; "be concise" is interpreted.
- **Name the reader, not the persona.** "A CFO who has to approve this on Thursday" steers more than "you are an expert CFO".
- **Put the one sentence that matters in the output block.** A model that knows which sentence earns the token it is writing for will write that sentence.
- **Never order a model to "be accurate".** Give it the checks instead; accuracy is a behaviour, not an adjective.

## The three tiers

| Tier | Use when | Blocks | Expected input | Expected gain over the tier below |
|---|---|---|---|---|
| **T0 Bare** | A small or fast model; one-off factual questions; anything you will not re-read | `<task>` + `<output>` | ~25-70 words | Baseline |
| **T1 Standard** | Default for work you will keep | `<role>`, `<context>`, `<task>`, `<rules>`, `<examples>`, `<output>` | ~150-400 words | Large on tasks with a reader, a format or a constraint. Small on chat. |
| **T2 Instrumented** | Agents, loops, anything run more than once | T1 + `<checks>`, `<ask-me>`, an evidence pack, a stop condition | 200-1200 words | Bought on tasks with a correct answer. Costs tokens on tasks without one. |

Two blocks belong to the instrumented tier. `<checks>` and `<ask-me>` are the machinery of a task whose answer can be verified and whose gaps can be asked about, so a prose task that carries them is borrowing machinery it will not use. That is why the writing variant in `VARIANTS.md` deletes both.

The tier is not a quality setting. It is a model setting. A 400-token instruction block written for a frontier model is, for a small model, four times as much instruction to obey with a third of the capacity. Anthropic's guidance for newer models says prompts written for earlier generations can raise cost, cause side effects, or no longer have an effect, and recommends removing verification instructions the model now performs unprompted.

## Fill-in guide, block by block

| Block | Ask yourself | The failure it prevents |
|---|---|---|
| `<role>` | Who is reading this, and what do they already know? | Generic register: an answer written for everyone. |
| `<context>` | What would a new colleague need to know on day one to do this task? What in my head is not in the prompt? | The answer is right for a different problem. |
| `<task>` | If I deleted every other line, would this one still produce the right answer? | The model optimises for the parts you mentioned. |
| `<rules>` | Which requirements would a competent person not do by default? | Rules that repeat the default cost tokens and reward nothing. |
| `<examples>` | Do my examples show the *shape* of a good answer, not the topic? | Over-copying the example's subject matter. |
| `<output>` | What does finished look like, and what is the one sentence that earns it? | A rambling answer with the answer in paragraph five. |
| `<checks>` | What has burned me before? (Numbers, citations, a deleted file.) | The same error, cheaper. |
| `<ask-me>` | Which decision would make me want to start over if it were guessed wrong? | A confident guess at the one thing that mattered. |

## Use it like a checklist, not a form

The template earns its bytes when it reminds you of something. The worst prompts in the studies are usually not badly worded; they are missing a reader, a format, or a constraint that the asker forgot was a constraint.

Writing the eight blocks takes about ninety seconds. Reading the answer you would have got without them, twice, takes longer.
