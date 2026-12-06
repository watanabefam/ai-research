# Variants

The eight blocks do not change. What changes is which blocks earn their bytes, and what goes in them. Each variant below is the same template, cut to the work.

---

## 1. Writing prose

Worth its bytes: `<role>`, `<rules>`, `<examples>`, `<output>`. Cut `<checks>` and `<ask-me>`: a draft has no answer to verify, and a revision is cheaper than a question.

```text
<role>
  You write prose a busy person would choose to read. Not documentation, not a
  summary of what you might have said.
</role>

<context>
  - Reader: <who, and what they already know>.
  - Facts: <the three or four facts the piece must respect, with source>.
  - Register: <one exemplar paragraph from something you would be proud of>.
</context>

<task>
  Write a <genre> of <length> answering <question>.
</task>

<rules>
  - Start inside the subject. The first sentence carries content, not framing.
  - Vary sentence length on purpose. Unbroken medium sentences are a habit.
  - Be specific or be quiet. Name the number, the thing, the hour.
  - If a fact is missing, say so in one line instead of inventing one.
</rules>

<examples>
  <example>
    <input>What is a cache?</input>
    <output>A cache is a copy of an answer kept closer to the person asking. The first
    visitor makes the server do the work; the second one gets the copy.</output>
  </example>
</examples>

<output>
  <Genre-specific shape. Explainer: definition, mechanism, limit. Report: finding,
  evidence, recommendation.>
  Under <n> words. No bullet lists unless the content is genuinely a list.
  Whether this is <n> or <n/2> words, the reader must be able to say what the piece
  claimed in one sentence.
</output>

<brief>
  <the raw request>
</brief>
```

**Why two examples and not ten.** A second worked example improves output format as reliably as a persona prompt, and costs a fifth of the tokens. Ten examples buy a format *bias*; two buy a format *target*. Start at two. The exception is a task with a correct answer and a large model, where more examples keep helping (see *Many-shot in-context learning* in `evidence/README.md`).

**A measured loop instead of a longer prompt.** If you are going to revise, revise against a number. `prosewright` (a sibling tool) does exactly this: draft, lint the register, revise only what paid, and keep the revision only if the score fell and the facts survived. It is the executable version of the `<checks>` block.

---

## 2. Code

Worth its bytes: `<task>`, `<rules>`, `<examples>`, `<checks>`. Cut `<role>` (a function needs no costume) and `<output>` (the diff is the shape).

```text
<task>
  <One imperative sentence naming the file, the behaviour and the constraint.>
</task>

<context>
  - Repo conventions: <link to the file that states them, and quote the two that bind here>.
  - The bug or the missing behaviour, with how it was observed.
  - What must not change: <the public API, the file used by X>.
</context>

<rules>
  - Deliver what was asked, at the scope intended. No refactor beyond the request.
  - No defensive validation for cases that cannot occur; validate at system boundaries.
  - General-purpose solution. Do not special-case test inputs.
  - If the task is infeasible or the tests are wrong, say so instead of working around it.
</rules>

<examples>
  <example><input>the file, before</input><output>the file, after</output></example>
</examples>

<output>
  The diff, then one paragraph naming what you chose not to do and why.
  Tests: name the ones that would catch a regression, or say none exist.
</output>

<checks>
  <This block is the one to delete on the newest frontier models: they verify
  unprompted, and an explicit verification instruction can cause over-verification.
  Anthropic's guidance for Opus 5 says to remove it. Keep it on smaller models.>
</checks>

<brief>
  <the raw request>
</brief>
```

The last three rules are Anthropic's own words, paraphrased, from their newest model guidance. That is deliberate: the same three rules kept appearing, in different words, in every model generation's guidance page, which is a good sign that they describe something real instead of a generation's quirk.

---

## 3. Research

Worth its bytes: `<task>`, `<checks>`, `<output>`, and a one-line evidence ledger. Cut `<examples>`.

```text
<role>
  You research and then answer. You do not answer from memory when a source exists.
</role>

<task>
  Answer <question>, from sources you name, and say which claims you could not verify.
</task>

<rules>
  - Every claim that could be wrong gets a source with a date.
  - Separate what the source says from what you infer from it.
  - When two sources disagree, say so; do not average them.
  - Search in English, even if the answer is in another language.
</rules>

<output>
  1. The answer in three sentences, first.
  2. What supports it, numbered, each with a link.
  3. Contested points and what would settle them.
  4. What I could not verify, in one line.
</output>

<checks>
  Before sending: for each numbered claim, point at the sentence in the source that
  supports it. If you cannot, move the claim to section 4.
</checks>

<brief>
  <the raw request>
</brief>
```

**Why "section 4" has a number.** A model asked to admit uncertainty with no place to put it will mention it in the third paragraph, or not at all. A block with a number in it gets filled. That is the most repeatable cheap trick in this entire repository, and it is the mechanism behind both the `<output>` and `<checks>` blocks.

---

## 4. Analysis with data

Worth its bytes: `<context>` (the data dictionary), `<rules>`, `<output>`, `<checks>`. Cut `<examples>`, unless you want a specific chart type.

```text
<context>
  Data: <path or pasted table>. Columns: <name: type, units, null rate>.
  Known problems: <duplicates, one column measured differently after June>.
  The decision this analysis feeds: <who decides, what they need to decide, by when>.
</context>

<task>
  Answer <the decision> from the data, and name the number that would change the decision.
</task>

<rules>
  - Show the query or filter that produced every number.
  - Distinguish "not significant in this sample" from "not present".
  - State the comparison group.
</rules>

<output>
  1. The decision the data supports, in one sentence.
  2. The three numbers it rests on.
  3. What would change the answer.
  4. Method, in five lines or fewer.
</output>

<checks>
  Re-run one number by hand from the raw data before sending. If it does not match,
  find out which one is wrong.
</checks>

<brief>
  <the raw request>
</brief>
```

"The number that would change the decision" is the whole block. It is what turns a summary into an analysis, and it is the single line most often missing from a real-world data prompt.

---

## 5. Agents and long tasks

This is the T2 tier, and it is the one that changes the shape of the template rather than its content.

```text
<task>
  <The goal, stated once. Then the definition of done, in observable terms.>
</task>

<context>
  - Environment: <repo, tools, credentials present, network access>.
  - Prior state: <what was already tried, and why it stopped>.
  - Irreversible actions: <the two or three that need my approval>.
</context>

<rules>
  - Finish the whole task. Do not leave stubs or placeholders.
  - Ask for approval before <irreversible things>; everything else, decide yourself.
  - When you are deciding between two approaches, pick one and see it through.
  - Put what you learned in <file> so a restarted agent does not repeat the search.
</rules>

<checks>
  Before you report done: point at the evidence, per definition-of-done item.
  Run the tests you touched. Report failures by name.
</checks>

<output>
  Final message: what changed, the evidence, what is next.
  A reader who only sees the last message has the full picture.
</output>

<brief>
  <the raw request>
</brief>
```

Three things differ from T1:

1. **The rules about scope are inverted.** A writing task needs "do not invent facts". An agent task needs "do not quietly narrow the task", which is Anthropic's own observed failure mode on Opus 5 and its guidance page's word for it: the model expands or transforms the scope rather than delivering what was asked.
2. **Written memory is part of the prompt.** A note file the agent reads at the start and writes to as it goes is worth more than any single instruction, because it survives compaction. This is context engineering rather than prompting: *the smallest set of high-signal tokens*, at *each* step, not at the first step.
3. **The stop condition is in the prompt, not in your patience.** "Done when these three checks pass" is cheaper than you stopping the agent after the fourth wrong attempt.

Anthropic's long-running-agent guidance recommends exactly this combination (initialiser, progress file, verifier, clean hand-off), and their context-engineering essay states the principle the whole repository is built on.

---

## Which variant, in one table

| Work | Blocks you fill | Blocks you delete | The one rule that pays |
|---|---|---|---|
| Writing | all but checks | — | Start inside the subject |
| Code | task, rules, checks | role | Deliver what was asked, at the scope intended |
| Research | task, output, checks | examples | A source per claim, and a place to admit ignorance |
| Analysis | context, task, output, checks | examples | The number that would change the decision |
| Agents | all, plus memory file | — | Finish the whole task; ask before the irreversible ones |
