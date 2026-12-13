---
name: hydro-swarm
description: Run a fleet of parallel Hydro workers on one goal in one of four shapes (partition, race, gauntlet or scout), then drain them, merge the results and verify the whole. Use for "swarm this", bulk migrations, audits, competing designs, multi-angle reviews or broad exploration. For a single delegated job use get-lazy.
---

# Hydro Swarm

`get-lazy` hands off one job. `hydro-swarm` runs a fleet and owns the merge.

## Principles

1. **Plan the split before spawning.** The partition is written down and checked before any worker starts.
2. **Disjoint writes or isolated worktrees.** Never two writers on one file in one checkout.
3. **Drain completely.** Wait for every worker, and never merge partial results silently.
4. **The merge is the work.** Spawning is easy; dedupe, conflict resolution and final verification are the job.

## Shapes

| Shape | Use for | Workers get | Winner / result |
|---|---|---|---|
| **Partition** | migrations, audits, backfills, codemods | disjoint slices (files, modules, items) | union of slices |
| **Race** | uncertain design, perf tuning, tricky bugs | the same goal, different approaches | best by Co-Chief tests + quality rubric |
| **Gauntlet** | pre-merge review | the same diff, different judges | merged findings |
| **Scout** | "how does X work", unfamiliar codebase | the same question, different angles | combined map |

## Procedure

1. **Define** the goal, the done-when and the shape.
2. **Split** into a table: worker → slice/approach → owned files → done-when. Check that write sets do not overlap.
3. **Size:** 2–8 workers. More only if the user asks. Prefer fewer, larger slices over many tiny ones.
4. **Isolate:** code-writing workers get their own worktree when available; read-only workers share.
5. **Spawn all workers in one message**, each with a full `get-lazy` brief, run in the background.
6. **Drain:** wait for the notifications without polling. Record each result as it lands.
7. **Merge** by shape (below).
8. **Verify the whole:** full build plus the full test suite plus Co-Chief's verdict on the combined result.
9. **Report** the table: worker → slice → result → verified.

## Merge rules by shape

- **Partition:** apply slices in a stable order, and rerun the tests after each one if they interact. Fix semantic conflicts, such as a renamed symbol used by another slice.
- **Race:** score each entry on rule tests passed, then on diff size, then on quality findings. Keep one, discard the rest completely; never mix halves of two approaches without re-verifying.
- **Gauntlet:** dedupe findings by `file:line` and claim. Keep the highest severity. Conflicting verdicts → read the code yourself.
- **Scout:** merge into one map; where scouts disagree, the cited code decides.

## Specialized rules

- Each worker returns a fixed shape so merging is mechanical.
- A worker that times out or crashes is re-run fresh once; a second failure marks its slice FAILED in the report.
- Races need an objective judge decided **before** spawning (tests, benchmark numbers), never "looks best".
- Bulk edits by pattern: first run one worker on one slice, check it, then swarm the rest with that worker's diff as the example.

## Edge cases

| Situation | Do |
|---|---|
| Slices turn out to depend on each other | Stop the swarm, merge what is done, and sequence the rest |
| Every race entry fails the tests | The approach space is wrong: `reframe` or `first-principal` before racing again |
| Merge breaks tests that each slice passed alone | Bisect by slice order to find the interacting pair |
| One slice is 10× bigger than the others | Re-split it; never let one worker carry the swarm |
| Agent limit is hit | Run in waves, keeping the same table and merge rules |

## Anti-patterns

- Spawning before writing the split.
- Merging while workers are still running.
- Declaring success from worker reports without the combined test run.
