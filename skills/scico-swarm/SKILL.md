---
name: scico-swarm
description: Run parallel scico-agents on independent slices (partition, race, gauntlet or scout) and merge. Automatic in Scico mode; users may ask for it.
---

# Scico swarm

Fan out only what can really run in parallel, then merge into one verified whole. The caller (Captain, or the user's main chat) owns the split and the merge; workers own their slices. Workers never spawn workers, and every worker is a fresh agent.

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
| **Partition** | the build phase, migrations, audits, codemods | disjoint slices | the union |
| **Race** | uncertain design, perf tuning | one goal, different approaches | the winner by an objective judge fixed **before** spawning (Arbiter's tests, benchmark numbers) |
| **Gauntlet** | pre-merge review | the same `.scico/review.diff`, different judges | deduped findings, highest severity kept |
| **Scout** | "how does X work" | one question, different angles | one map; cited code settles disagreements |

## Steps

1. Write the split: worker → slice or approach → owned files → rule IDs → scicobook task → done-when. **Check that write sets do not overlap.**
2. Size it: 2–8 workers; fewer, larger slices beat many tiny ones. Code writers get their own worktree when available.
3. Spawn all workers in one message, in the background, each with a pointer brief (`scico-mode`, `references/delegating.md`) and a fixed return shape.
4. Wait for the notifications without polling; record each result as it lands.
5. Merge by shape. Partition: apply in a stable order, rerun tests after interacting slices, fix semantic conflicts. Race: keep one entry completely, never mix halves.
6. Verify the whole: build, the affected tests, then Arbiter's batched verdict. The full suite stays for the final gate.
7. Report worker → slice → result → verified.

## Cases

| Situation | Do |
|---|---|
| A worker crashes or times out | Re-run it fresh once; a second failure marks the slice FAILED |
| Success reported but the diff is empty, or it left its files | Failure; revert and re-brief with the boundary explicit |
| Slices turn out to depend on each other | Stop, merge what is done, sequence the rest |
| Every race entry fails | The approach space is wrong: `reframe` or `first-principal` first |
| Merge breaks tests each slice passed alone | Bisect by slice order to find the interacting pair |
| One slice is 10× the others | Re-split it |
| Bulk edit by pattern | One worker on one slice first; swarm the rest with its diff as the example |
| Agent limit hit | Run in waves with the same table |

Never spawn before the split is written, merge while workers run, or call success from reports without the combined run. No secrets in briefs.
