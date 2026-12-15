---
name: interrogate
description: Reproduce a bug or failing claim, then debug it through the Scico review agents until a run proves the cause.
---

# Interrogate

A bug is a suspect until a run clears or convicts it. This skill **finds the reproduction first, then debugs through our own review rubrics and agents**, and only keeps what a run proves.

## 1. Reproduce (no repro, no debugging)

Smallest steps, script or test that shows it; note the rate (10/10, 3/10). Pin the facts: exact error text, versions, input, environment, config, data, and when it started (`git log`, `git bisect run <test>`).

| Kind | Reproduce by |
|---|---|
| Regression | `git bisect run` on the repro |
| Flaky | loop it 50×, log seed, time, order; suspect time, order, shared state, races |
| Works here, fails in CI or prod | diff versions, env vars, locale, time zone, filesystem case, CPU count |
| Heisenbug | non-blocking logging, record-replay, more parallelism |
| Data-dependent | capture the input and shrink it |
| Cannot reproduce | add targeted logging at the assumed links; report `not reproducible` with the evidence. Do not guess a fix |

## 2. Draw the chain

Input → each step → wrong output. Mark every link **verified** (you saw it) or **assumed**. Bugs live in the assumed links.

## 3. Debug through the review agents

Give the repro and the chain to the agents that already know how to read code critically. They find; **you** keep only what a run proves.

| Agent | Brief it with | Returns |
|---|---|---|
| `explorer` | "Where is X written, who calls Y, every writer of this state" | `path:line` map of the assumed links |
| `scico-reviewer` | the repro, the suspect files, the output | candidate causes with failure scenarios (`scico-review` rubric) |
| `scico-quality-reviewer` | the suspect module | structure that invites the bug: duplicated logic, hidden state, spaghetti branches |

Only the main chat spawns them (Captain in a Scico session; outside it, ordinary subagents with the same briefs), in parallel on one shared file list. **A scico-agent cannot spawn agents:** it runs steps 1, 2, 4 and 5 alone and lists in its report which of these briefs Captain should send. A candidate is **dropped** unless you can show its command and output.

## 4. Prove it both ways

State the root cause in one sentence; it must explain **every** symptom. Fix it; the repro now passes. Revert the fix; the repro fails again. Fix works but the cause is unexplained → report a mitigation, not a fix.

## 5. Prevent

A regression test (one, behavioral), then `make-it-impossible` if the mistake class can recur. A business-rule ambiguity behind it is a rules bug: `rules-of-the-game`.

Output: root cause (one sentence), the evidence chain (verified links with sources), the fix, the regression test, the prevention proposal, and what the agents suggested that a run disproved.
