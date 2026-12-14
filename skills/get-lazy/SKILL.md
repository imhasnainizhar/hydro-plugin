---
name: get-lazy
description: Delegate one job to the right Hydro agent instead of doing it inline, whether that is a parallel side task, a search or a slice of work, with a brief that stands on its own and a check of the result. Use when work is independent, parallelizable, or would flood the main context. For many workers at once use hydro-swarm.
---

# Get Lazy

Good laziness: whatever someone else can do in parallel, hand off. Your attention goes to what only you can decide.

## Principles

1. **Delegate reading, not deciding.** If you need deep understanding to make a call, read it yourself. Delegate the sweep that feeds the call.
2. **A brief stands alone.** The worker starts cold: no chat history, no memory of your plan.
3. **Parallel by default.** Independent jobs go out in the same message.
4. **Trust, then verify.** Every report is checked against reality before it counts.

## Pick the worker

| Job | Agent | Why |
|---|---|---|
| "Where is X / what calls Y / how is Z wired" | `explorer` | Read-only, cheap model, returns pointers |
| Small, fully specified change (script, rename, fixture, config) | `coder` | Mini-job of Chief, no planning needed |
| A real slice of the build with its own done-when | `hydro-agent` | Runs the `hydro-agent` skill: owns its files, stays in bounds, verifies |
| Tests, rule challenges, verdicts | the standing `co-chief` (wake, don't spawn) | Independence |
| Bugs/security, maintainability, comments | `hydro-reviewer`, `hydro-quality-reviewer`, `gray-hunter` | Read-only judges |

## Brief template

```
Goal: <one outcome sentence>
Why: <what decision this feeds>
Context: <pointers: path:line, rule IDs, commands; no pasted files>
Owns: <exact files it may change, or "read-only">
Constraints: <deps, style, do-not-touch>
Done when: <observable check>
Return: <shape and size, e.g. "≤ 15 lines: verdict, then path:line bullets">
```

## Specialized rules

- **Disjoint writes.** Two writers never own the same file. If they must, run them in sequence.
- **No delegation of delegation.** Workers do not spawn workers. Fan-out belongs to Chief (`hydro-swarm`).
- **Model fit.** Searches go to cheap models (explorer). Judgment, design and reviews use the strong model.
- **One retry, then rethink.** If a worker fails, give a fresh worker the original brief plus the failure. If that fails too, the brief is the problem. Sharpen it (`sharpen`).
- **Background long jobs.** Anything over a couple of minutes runs in the background. Do not poll; you will be notified.
- **Secrets never ride in briefs** (`hydro-secure-context-from-monster`).

## When NOT to delegate

- The job is under ~3 tool calls; delegating costs more than doing it.
- It needs the conversation's nuance that cannot be written down briefly.
- You are about to decide based on it and need first-hand certainty.
- It touches files another worker currently owns.

## Edge cases

| Situation | Do |
|---|---|
| Worker reports success but the diff is empty | Treat as failure; check `git status` in its checkout |
| Worker went outside its owned files | Revert those changes; re-brief with the boundary explicit |
| Two explorers disagree | Read the cited lines yourself; the code is the tiebreaker |
| Worker asks a question mid-job | Answer it from the brief's intent; if it is a real decision, ask the user |
| Report too long | Keep the summary; ask for the shape you specified next time |

## Done when

Every delegated job is verified against its done-when, and the main thread holds conclusions, not payloads.
