# Evidence

Every rule in this repository traces to one of three places, listed in descending order of how much weight it deserves.

1. **Anthropic's published guidance** for current models. It describes model behaviour and is the source for the process and context rules. It is also vendor guidance, and it changes between model generations, which is why it is not the only source.
2. **Peer-reviewed measurement.** These are the numbers. Twelve claims are registered below with their identifiers; each resolves.
3. **A stated mechanism.** Where neither 1 nor 2 has an answer, the repository states the mechanism plainly enough that you can check it against your own experience and disagree. Those sentences are marked.

## What was checked, and what was not

* Every DOI and arXiv identifier below was resolved and its title checked against the paper it is cited for. Two identifiers in the first draft resolved to the wrong paper (OSWorld, not *Many-Shot*; *The Garbling Trick*, not *Worst Prompt*), and were corrected. That is the argument for resolving identifiers rather than trusting a search result.
* The Anthropic guidance was read from `platform.claude.com` in December 2026, not from a summary of it.
* **Not** checked: a live A/B on model outputs. No API key or local model was available in this environment, so no arm of the experiment in `prompting/MEASURING.md` has been run by the author. The harness is there so that the claim can be tested rather than taken on faith. Any sentence in this repository that depends on an unrun experiment says so.

## The claim register

| # | Claim | Source | What it does to the template |
|---|---|---|---|
| 1 | Reformatting the *same* content (spacing, casing, separators) moved LLaMA-2-13B by up to **76 accuracy points**; median spread **7.5 points** across ten formats. Sensitivity survives more scale, more shots and instruction tuning. | Sclar et al., ICLR 2024, [arXiv:2310.11324](https://arxiv.org/abs/2310.11324) | Do not spend bytes on cosmetic format. Spend them on stating what is wanted. |
| 2 | GPT-3.5-turbo varied by up to **40%** on a code-translation task across plain text, Markdown, JSON and YAML. GPT-4 was more robust. No format was best across models: the overlap between two model series' top templates (IoU) was often under **0.2**. | [arXiv:2411.10541](https://arxiv.org/abs/2411.10541) | Prescribe *roles* (task, context, output) rather than a format (JSON, XML). A format you tuned for one model does not transfer. |
| 3 | Constraining large models to brief answers raised accuracy by **26.3 points**, shrank an inverse-scaling gap from 44.2% to 14.8% (t=7.80, p<0.0001), and produced outputs **60% shorter**. | [arXiv:2604.00025](https://arxiv.org/abs/2604.00025) (preprint, 2026) | The `<output>` block always carries a length budget, and the budget is a quality control, not only a cost control. |
| 4 | Sampling k reasoning paths and majority-voting (self-consistency): GSM8K **+17.9%**, SVAMP +11.0%, AQuA +12.2%, StrategyQA +6.4%, ARC-challenge +3.9%. | Wang et al., [arXiv:2203.11171](https://arxiv.org/abs/2203.11171) | "Ask again" costs k times the input and buys accuracy only when answers are checkable. Put it in `<checks>`, not in `<task>`. |
| 5 | Eight chain-of-thought exemplars reached state-of-the-art GSM8K accuracy with a 540B model; the authors report the ability "emerges naturally in sufficiently large language models". | Wei et al., [arXiv:2201.11903](https://arxiv.org/abs/2201.11903) | Ask for the reasoning, do not chant a phrase, and make the request conditional on the model being capable of it. |
| 6 | 162 personas across 4 model families, 2,410 factual questions: most personas had **no statistically significant effect** on accuracy versus no persona. | [arXiv:2311.10054](https://arxiv.org/abs/2311.10054), EMNLP Findings 2024 | Persona is a voice lever, not an accuracy lever. The `<role>` block names the *reader*, which is a constraint; it does not appoint an expert. |
| 7 | Moving from a few examples to hundreds gave **significant gains** across generative and discriminative tasks, and many-shot learning can **override pretraining biases**. | Agarwal et al., [arXiv:2404.11018](https://arxiv.org/abs/2404.11018) | Examples are the most load-bearing bytes per token on a capable model. Two by default, more where the format matters. |
| 8 | The most-copied internet checklist (tip the model, threaten penalties, repeat the instruction, assign a persona) was verified by **human judges**, on LLaMA-1/2 and GPT-3.5/4, with no controlled automatic study. | [arXiv:2312.16171](https://arxiv.org/abs/2312.16171) | Not worthless, not portable. It is the reason the template has tiers and names which model each tier is for. |
| 9 | Across five prompt settings, GPT-4, Llama-2-70b and Gemini Pro all performed **better on English prompts** than on Bangla, Hindi or Urdu prompts. | [arXiv:2410.13153](https://arxiv.org/abs/2410.13153) | Write the instruction in English when accuracy matters, and ask for the answer in the reader's language. |
| 10 | Generate, get feedback from the same model, refine: **gains across 7 tasks** with no training data and no extra models. | Madaan et al., [arXiv:2303.17651](https://arxiv.org/abs/2303.17651) | One measured revision. Keep it only if it measured better, which is the `<checks>` block's job. |
| 11 | Prompt-structure taxonomies are conceptual: the PICCO paper says explicitly that it makes **no claim of empirical validation** as an optimisation method. | [arXiv:2604.14197](https://arxiv.org/abs/2604.14197) | The eight blocks are a checklist, not a performance guarantee. The evidence pack is what adds the guarantees. |
| 12 | LLM performance is "**acutely sensitive to the phrasing of prompts**", and robustness work on task-level instructions does not transfer to the diversity of real user queries. | [arXiv:2406.10248](https://arxiv.org/abs/2406.10248) | Rules must be about intent, not phrasing. Any specific wording in this repository is an example, not a mandate. |

## What the research disagrees about

Two things, and both are represented in the template as a branch rather than a rule.

**Chain-of-thought: always, or only on capable models?** The original result is large-model behaviour, and the same study's authors report the ability emerging with scale (claim 5). On a small model, asking for steps can be neutral or worse. The template makes reasoning implicit (the reasoning block in `<output>`) and tells you to skip it below a threshold. The threshold is yours to find, and the experiment in `prompting/MEASURING.md` finds it in an afternoon.

**Instructions vs. examples: which is load-bearing?** The template gives you both blocks. Anthropic's guidance leans on instructions, and says plainly that "adjectives move a model very little; paired examples move it a lot" (their words, from the prose-register exemplar pack). The measurement literature leans on examples: they are the lever with a corpus behind it.

The documented decision in this repository, since a template has to pick: **instructions for what to do, examples for what it should look like.** Neither does the other's job.

## Anthropic's documentation, by what it settles

| Document | What it settles in this repository |
|---|---|
| [The 4D Framework](https://academy.claude.com/courses/ai-fluency-framework-foundations/the-4d-framework) and the [AI Fluency cheat sheet](https://assets.claude.com/4396730ed190e691a3712cf2fd6bfe35509deca2.pdf) (Dakan & Feller, 2025, CC BY-NC-SA 4.0) | The template is the *Description* competency: Product Description (what, format, audience, style), Process Description (how), Performance Description (behaviour while working). Discernment and Diligence are the reader's job, and no template can do them. |
| [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) | "Golden rule": show your prompt to a colleague with minimal context. Examples steer format and tone most reliably. Being clear and direct; structured with XML tags where it aids the reader; not over-prompting. |
| [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | The guiding principle quoted twice in this repository: *find the smallest set of high-token-signal tokens that maximise the likelihood of your desired outcome*. Context rot; compaction; notes outside the window; sub-agents returning summaries. |
| [Prompting Claude Opus 5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5) | Scope rules: deliver what was asked; remove explicit verification instructions on models that verify unprompted (they cause over-verification and waste tokens); "only report high-severity issues" makes a model report less, so ask for everything and filter in a second pass. |
| [Prompting Claude Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2) | Two rules that older models needed and newer ones punish. A token budget shown to the model changes how much it spends (removing a large one lowered cost at equal performance). Cautious instructions accumulate through memory and notes until the model asks for approvals it does not need. |
| [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) | The degree-of-freedom rule: match specificity to the task's fragility. High freedom for open problems, low freedom (exact steps) where an operation is fragile. Default assumption: "the model is already very smart". |
| [Writing tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) and [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) | `prompting/VARIANTS.md`, agent section: the stop conditions, the written memory, the completed task rather than the stub. |

## Where this repository is weakest

- **Wolf hardware.** No arm of the experiment was run here. Every ratio claim is a claim about the literature and about the mechanisms, not about your model.
- **Two of the twelve claims are preprints.** Claim 3 (brevity) and the PICCO claim were published in 2026 and have not had the years of replication that the 2022-2024 claims have had. The template uses claim 3 for a direction (a length floor with a correctness floor), not for the 26.3-point number.
- **The taxonomy block is a convention.** PICCO and this repository's eight blocks overlap substantially. The overlap is what a template should be: a reminder of the standard components, not a discovery.
