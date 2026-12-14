---
name: scico-swarm
description: Fan out. Run a fleet of parallel Scico workers on one goal in one of four shapes (partition, race, gauntlet or scout), then drain them, merge the results and verify the whole. In Scico mode Chief runs it automatically whenever a task splits into independent subtasks (disjoint files, no dependency) so several scico-agents work at once. The user can call it explicitly ("swarm this", "run it in parallel") for bulk migrations, audits, competing designs, multi-angle reviews or broad exploration.
---

# Scico Swarm

Fan-out is how a task that can really run in parallel gets done by several agents at once, and how the result gets merged back into one verified whole. The caller (Chief, or the user's main chat) owns the split and the merge; the workers own their slices.

## When it runs

| Trigger | Do |
|---|---|
| **Scico mode, automatic.** A batch splits into two or more independent slices (disjoint files, no slice needs another's output) | Chief runs this skill without being asked and says in one line: "Splitting into N parallel slices." |
| **The user asks** ("swarm this", "do these in parallel", "fan out") | Run it, in any mode, even outside `/scico-mode` |
| The slices depend on each other, or only one slice exists | Don't swarm. One `scico-agent`, or one after another |
| The user says to keep it sequential | Keep it sequential |

Workers in Scico mode are `scico-agent`s for writing and `explorer` or the reviewers for read-only shapes.

## Principles

1. **Plan the split before spawning.** The partition is written down and checked before any worker starts.
2. **Disjoint writes or isolated worktrees.** Never two writers on one file in one checkout.
3. **Drain completely.** Wait for every worker, and never merge partial results silently.
4. **The merge is the work.** Spawning is easy; dedupe, conflict resolution and final verification are the job.

## Shapes

| Shape | Use for | Workers get | Winner / result |
|---|---|---|---|
| **Partition** | the build phase of a batch, migrations, audits, backfills, codemods | disjoint slices (files, modules, items) | union of slices |
| **Race** | uncertain design, perf tuning, tricky bugs | the same goal, different approaches | best by Co-Chief tests + quality rubric |
| **Gauntlet** | pre-merge review | the same diff, different judges | merged findings |
| **Scout** | "how does X work", unfamiliar codebase | the same question, different angles | combined map |

## Procedure

1. **Define** the goal, the done-when and the shape.
2. **Split** into a table: worker → slice/approach → owned files → rule IDs → done-when. Check that write sets do not overlap.
3. **Size:** 2–8 workers. More only if the user asks. Prefer fewer, larger slices over many tiny ones.
4. **Isolate:** code-writing workers get their own worktree when available; read-only workers share.
5. **Spawn all workers in one message**, each with a full brief (below), run in the background.
6. **Drain:** wait for the notifications without polling. Record each result as it lands.
7. **Merge** by shape (below).
8. **Verify the whole:** full build plus the full test suite plus Co-Chief's verdict on the combined result.
9. **Report** the table: worker → slice → result → verified.

## The brief

A worker starts cold. The brief is pointers, never pasted files or a retelling of the rules (`scico-mode`, `references/delegating.md`).

```
Goal: <one outcome sentence>
Rules: <BR/BH/NF IDs>  ·  Contract: <IF IDs>  ·  Ledger rows: <U-xx>
Read: scico/<files>, <CLAUDE.md / AGENTS.md or the rules/ files for this slice>
Owns: <exact files it may change, or "read-only">
Constraints: <deps, do-not-touch>
Done when: <observable check>
Return: <fixed shape and size so merging is mechanical>
```

## Merge rules by shape

- **Partition:** apply slices in a stable order, and rerun the tests after each one if they interact. Fix semantic conflicts, such as a renamed symbol used by another slice.
- **Race:** score each entry on rule tests passed, then on diff size, then on quality findings. Keep one, discard the rest completely; never mix halves of two approaches without re-verifying.
- **Gauntlet:** dedupe findings by `file:line` and claim. Keep the highest severity. Conflicting verdicts → read the code yourself.
- **Scout:** merge into one map; where scouts disagree, the cited code decides.

## Specialized rules

- Each worker returns a fixed shape so merging is mechanical.
- Workers do not spawn workers. Fan-out belongs to the caller.
- A worker that times out or crashes is re-run fresh once; a second failure marks its slice FAILED in the report.
- Races need an objective judge decided **before** spawning (tests, benchmark numbers), never "looks best".
- Bulk edits by pattern: first run one worker on one slice, check it, then swarm the rest with that worker's diff as the example.
- Secrets never ride in briefs (`scico-secure-context-from-monster`).

## Edge cases

| Situation | Do |
|---|---|
| Slices turn out to depend on each other | Stop the swarm, merge what is done, and sequence the rest |
| Every race entry fails the tests | The approach space is wrong: `reframe` or `first-principal` before racing again |
| Merge breaks tests that each slice passed alone | Bisect by slice order to find the interacting pair |
| One slice is 10× bigger than the others | Re-split it; never let one worker carry the swarm |
| Agent limit is hit | Run in waves, keeping the same table and merge rules |
| Worker reports success but the diff is empty | Treat as failure; check `git status` in its checkout |
| Worker went outside its owned files | Revert those changes; re-brief with the boundary explicit |

## Anti-patterns

- Spawning before writing the split.
- Merging while workers are still running.
- Declaring success from worker reports without the combined test run.
- Swarming work that is really sequential.
