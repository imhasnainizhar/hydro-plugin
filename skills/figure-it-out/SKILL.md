---
name: figure-it-out
description: Work out something unknown with no documented path (how to do a task, what a tool or system actually does, why something behaves oddly) by separating facts from guesses, ranking hypotheses and running the cheapest discriminating experiments until the answer is proven. Use for "figure out how to...", open-ended puzzles, undocumented systems, or when stuck.
---

# Figure It Out

Run experiments, not speculation. The answer is proven when an experiment would have shown you wrong and didn't.

## Principles

1. **Define done first.** What would a good answer look like, and how would you check it?
2. **Facts and guesses live in separate lists.** Never let a guess drift into the facts list without a test.
3. **Discriminate.** The best experiment is the one whose result splits your hypotheses, not the one easiest to run.
4. **Cheap first.** Reading one function or running one command beats a long chain of reasoning.
5. **Time-box.** When the budget runs out, report what you know and stop guessing.

## Procedure

1. **Frame:** the unknown in one sentence, plus the done-check. ("How does auth refresh? Done = I can name the file and trigger, and show a refresh happening.")
2. **Recall:** existing docs, code, logs, earlier decisions (`recall`).
3. **Facts list:** only things you saw directly (output, code, docs), each with its source.
4. **Hypotheses:** at least 3 when it isn't obvious. Include one that seems unlikely; surprises live there.
5. **Experiment table:**

| Hypothesis | Experiment | If true I'd see | If false I'd see | Cost |
|---|---|---|---|---|

6. **Run** the cheapest experiment that discriminates. Record the actual result.
7. **Update:** cross out disproven hypotheses and add new facts. If every hypothesis died, a "fact" is wrong, so recheck its source.
8. **Stop** when one hypothesis survives a test that could have killed it.
9. **Write it down:** the answer in 3 lines, the evidence, and what remains unknown.

## Experiment toolbox

- Read: one function, its callers, its tests (`explorer` for sweeps).
- Probe: a REPL, a minimal script, `--help`, `--verbose`/`DEBUG=*`, `strace`/network tab.
- Perturb: change one input and watch the output, or flip one config value.
- Bisect: `git bisect` for "when did this start"; binary-search inputs or config for "which part matters".
- Compare: a working versus a broken environment, diffing versions, env and config.

## Specialized rules

- One variable per experiment. Changing two at once teaches nothing.
- Keep every experiment reversible. Note the original value before you perturb it.
- Prefer primary sources: code and official docs over blog posts and memory.
- When an experiment surprises you, stop and explain the surprise before going on.
- Don't fix things mid-investigation unless the fix is itself the experiment.

## Edge cases

| Situation | Do |
|---|---|
| Unknown is a defect | Switch to `interrogate` |
| Goal is understanding, not one answer | Switch to `hydro-learn` |
| Can't run anything (no access) | Reason from code, but label every conclusion `unverified` |
| Answer depends on a third party's behavior | Check their docs or source; otherwise test against their sandbox |
| Several answers all "work" | Report them with tradeoffs; let the user or Chief choose |

## Anti-patterns

- Reasoning for 20 turns when a 5-second command would settle it.
- Reporting the first plausible hypothesis as the answer.
- Changing several things, seeing it work, and not knowing why.

## Done when

The answer survived a real test, the evidence is written down, and the remaining unknowns are named.
