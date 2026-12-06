# Overnight: can a prompt do this?

The short answer is no, and the reason teaches more than the answer. Nobody has a prompt that finishes a project unattended overnight. What exists, and has now been measured, is an arrangement that keeps an unattended agent from lying about being finished. Which is a smaller promise.

Those two sentences are the whole finding. The rest of this page is the evidence for them, and the working shape of the thing that does exist.

## Why a prompt cannot carry a night

A prompt sets up one attempt. An overnight project is a few hundred attempts in a row, and the failure mode that dominates at that length is not misunderstanding. The agent declares victory.

Two benchmarks measured this in 2026. [Long-Horizon-Terminal-Bench](https://arxiv.org/abs/2607.08964) gives 17 frontier models 46 tasks that humans need tens of minutes to hours to finish. The mean run burns 9.8M tokens and 88.9 minutes. Grok 4.5, the best, passes 28.3% of tasks. Across all 17 models the mean pass rate is 6.4%. Switch to a strict all-or-nothing threshold and 10 of the 17 models pass nothing at all, while near-misses outnumber genuine passes two to one.

Then comes the part that matters here. Among the 124 runs where the agent stopped on its own before the clock ran out, 14 were *false finishes*: the agent had done most of the work, decided it was done, and quit with twenty minutes still on the budget. The benchmark authors name the cause directly: agents *systematically overestimate completion and under-invest in final verification*. No wording fixes an agent that lies to itself about being finished.

[Goal-Autopilot](https://arxiv.org/abs/2606.11688) puts a number on the lie. Given the same inputs, agent systems that trust the model's own verdict declare success on work that fails a held-out check in 8.10% of runs (Reflexion) and 25.05% (StateFlow). On real repository patch tasks the second figure is 33.7%: one run in three confidently hands you a wrong patch. Under an external firewall that refuses any success claim whose check did not actually execute, fabrication falls to 0.95%, and to 0.67% on those patch tasks.

Here is the cost, stated plainly by the authors. On those same patch tasks the firewall's genuine success rate is **0.00%**. It converted 745 of 750 runs into honest stalls. The firewall does not make the agent more capable. It makes the agent *stop lying*, and over a night an honest stop beats a confident wrong answer that arrives at six in the morning and gets shipped.

## What actually works

The research converged on one architecture from three directions, and it is not a template.

The **goal is compiled once into a finite-state machine**: a set of states, each carrying a check that a program can run and that either passes or fails. A scheduler then advances the machine one step at a time. Each step loads the whole state from disk, does one unit of work, executes that state's check, and writes the state back. The model never carries a growing conversation. It re-reads the file. Two consequences follow. Per-step context stays flat no matter how long the night gets, and a crash costs you one step rather than the run. [Separate work on crashed agents](https://arxiv.org/abs/2612.00477) finds recovery depends on exactly this: putting the work state on disk rather than in a context window.

So the answer to your question is a shape, and it looks like this:

```text
goal.txt        the project, written as a definition of done you could check
plan.json       states, each with an executable check, and a retry bound
state.json      cursor, attempts, history. Written atomically, committed.
run.sh          while :; do tick; done      one tick = load, act, check, save
gate.sh         runs the check. The only thing allowed to say DONE.
```

Five files, no clever prompt. The template in `TEMPLATE.md` still does its job here, and it does it in `goal.txt` and in the instructions for compiling that goal into states, which is the prompt the night turns on. Everything else has to be code.

## The prompt that does carry weight

Only one prompt in this architecture decides whether the night is wasted: the one that turns your project into checks. Get it wrong and the plan covers the wrong thing, every check passes, and the machine reports success on work you never asked for. The paper calls this plan coverage, and it is honest that it cannot be proved, only audited.

So write that prompt to produce checks a script can run, not descriptions of success. "Tests pass" is a check. "Code is clean and well-organised" is not, and any state carrying a check like that is a state the agent will argue its way past at 3am.

Two rules follow, and both are cheap:

- **Every state's check must be a command with an exit code.** If you cannot write the command before the run starts, the state is not ready to be in the plan.
- **The definition of done must fail on today's code.** Run your gate before you start. A gate that passes an unfinished project is a gate that will pass an unfinished project at dawn.

## What to expect in the morning

Plan for the agent to stall, and design the stall to be useful. In the measured runs, 88% of firewall refusals came from the coverage audit catching a plan that could not prove its own goal, and almost every result was an honest stall. Your overnight run will most likely end in a state file that says *stopped at state 7, check failed, three attempts, here is the log*. You can read it, trust it, and resume from it, which beats a paragraph claiming the work is complete.

Set the loop to commit state after every step. Then the morning conversation is not *what did you do* but *where did you stop, and what would unblock it*. Bring the log, restart the loop, go to work. Nothing more ambitious than this has been demonstrated for a night of unsupervised work.

## What is not claimed here

The author ran no overnight loop for this page. Every number above comes from the benchmark papers named alongside it. The five-file layout reads the architecture out of those papers; nobody has run it here.

Two of the three sources are 2026 preprints. Long-Horizon-Terminal-Bench is from Tencent and reports its own leaderboard; Goal-Autopilot reports its own firewall with a theorem whose assumptions it states. Neither has been independently replicated as far as this repository knows. Agreement between them is the reason to believe the direction; the exact percentages deserve less trust.