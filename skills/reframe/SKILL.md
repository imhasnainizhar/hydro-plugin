---
name: reframe
description: Step back and restate a problem through different lenses (user goal, inversion, data shape, constraint removal, smaller scope, analogy, time and owner) to find a simpler or better solution, then commit to the frame that makes the solution simplest. Use when stuck, when a solution feels heavy, when every option looks bad, or on "reframe".
---

# Reframe

Hard problems are often easy problems in a bad frame. Change the frame before you change the code.

## Principles

1. **The stated problem is a hypothesis.** It may be the wrong problem, or the right one at the wrong level.
2. **Simplest solution wins the frame.** Judge a frame by how simple it makes the solution, not by how clever it is.
3. **Time-boxed.** One pass through the lenses, then commit. Reframing is not a way to avoid deciding.
4. **The original frame can win.** If no lens helps, say so and proceed.

## Lenses

Write one line per lens. Skip any that clearly don't apply.

| Lens | Question |
|---|---|
| **User** | What is the user actually trying to get done? Is this task even on that path? |
| **Inversion** | What would guarantee failure? Is the current plan doing any of that? |
| **Data** | If the data were shaped differently (stored, indexed, precomputed), would the problem vanish? |
| **Constraint** | Which "must" is really a "we assumed"? What becomes possible without it? |
| **Smaller** | What's the 10% version that delivers 80%? Can it ship first? |
| **Analogy** | What known problem is this a special case of (cache, queue, state machine, diff, search)? |
| **Time** | Does it have to happen now, synchronously, or can it be async, batched or lazy? |
| **Owner** | Should this be solved here, or by another layer, service, library or a human process? |
| **Delete** | What if we removed the feature or code causing the problem? |

## Procedure

1. Write the current frame: problem, constraints and the solution on the table.
2. Note why it feels wrong: too complex, too slow, too risky, every option bad.
3. Run the lenses.
4. Pick the frame with the simplest solution. State what it gives up.
5. Check it against the business rules: a reframe can't silently break one.
6. If it changes scope or behavior the user asked for, confirm with them.
7. Continue, and log the reframe in `recipe-pls`.

## Examples

- "Make the report query fast" → **Data:** precompute nightly; the report is daily anyway.
- "Sync two databases in real time" → **Owner:** make one the source of truth; the other reads through.
- "Handle 15 edge cases in the date parser" → **Constraint:** accept only ISO 8601 at the boundary.
- "Retry logic is getting complex" → **Analogy:** it's a queue with backoff; use the platform's queue.

## Edge cases

| Situation | Do |
|---|---|
| Reframe makes the user's request unnecessary | Present it as an option with the evidence; don't decide alone |
| Several lenses give good frames | Pick the simplest; mention the runner-up in one line |
| Stuck because of missing facts, not framing | This is `figure-it-out`, not reframe |
| Design needs a full rebuild from fundamentals | Escalate to `first-principal` |

## Done when

You've committed to a frame, can say in one sentence why it's simpler, and know what it gives up.
