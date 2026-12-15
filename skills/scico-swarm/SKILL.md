---
name: scico-swarm
description: Run parallel scico-agents on independent slices (partition, race, gauntlet or scout) and merge. Automatic in Scico mode; users may ask for it.
---

# Scico swarm

Fan out only what can really run in parallel, then verify the whole. The caller (Captain, or the user's main chat) owns the split; workers own their slices. Workers never spawn workers, and every worker is a fresh agent. All workers write in the same checkout: disjoint file lists are what keep them safe, so there is nothing to merge.

## Run it when

| Trigger | Do |
|---|---|
| Scico mode, a batch splits into 2+ slices with disjoint files and no shared output | Run without being asked; tell the user "Splitting into N parallel slices." |
| The user asks ("swarm this", "in parallel") | Run it, in any mode |
| Slices depend on each other, or there is one | Do not swarm |
| The user wants sequential | Keep it sequential |

## Shapes

| Shape | For | Workers get | Result |
|---|---|---|---|
| **Partition** | the build step, migrations, audits, codemods | disjoint slices | the union |
| **Race** | uncertain design, perf tuning | one goal, different approaches, each a throwaway `prototype` in its own `.scico/prototypes/<entry>/` folder | the winner by an objective judge fixed **before** spawning (benchmark numbers, a measured answer); the winning approach is then built as a normal slice |
| **Gauntlet** | pre-merge review | the same `.scico/review.diff`, different judges | deduped findings, highest severity kept |
| **Scout** | "how does X work" | one question, different angles | one map; cited code settles disagreements |

## Steps

1. Write the split: worker → slice or approach → owned files → rule IDs → scicobook task → done-when. **Check that write sets do not overlap.**
2. Size it: 2–8 workers; fewer, larger slices beat many tiny ones.
3. Spawn all workers in one message, in the background, each with a pointer brief (the brief shape in `scico-mode`) and a fixed return shape.
4. Wait for the notifications without polling; record each result as it lands.
5. Combine by shape. Partition: the slices are already in place; rerun the affected tests of every slice together. Race: keep one entry completely, never mix halves. Scout and gauntlet: merge the answers, cited code settles disagreements.
6. Verify the whole: build and the affected tests of every slice together (in Scico, a `run-checks` scico-agent runs them; the full suite is its own step).
7. Report worker → slice → result → verified.

## Cases

| Situation | Do |
|---|---|
| A worker crashes or times out | In Scico, `scico-mode`'s retry rule; otherwise re-run it fresh once, then mark the slice FAILED |
| Success reported but the diff is empty, or it left its files | Failure; revert and re-brief with the boundary explicit |
| Slices turn out to depend on each other | Stop, merge what is done, sequence the rest |
| Every race entry fails | The approach space is wrong: `reframe` or `first-principal` first |
| Tests each slice passed alone fail together | Find the interacting pair, then one scico-agent fixes it with both slices' files |
| One slice is 10× the others | Re-split it |
| Bulk edit by pattern | One worker on one slice first; swarm the rest with its diff as the example |
| Agent limit hit | Run in waves with the same table |

Never spawn before the split is written, or call success from reports without the combined run. No secrets in briefs.
