---
name: sharpen
description: Turn a vague request, plan, brief or prompt into a precise one with an outcome goal, observable done-checks, constraints, non-goals and only the questions that change the approach. Removes adjectives without numbers and picks the conservative reading when two remain. Use when a task is fuzzy, before delegating, before big work, or on "sharpen this".
---

# Sharpen

A sharp request can be checked. A dull one is argued about after the work is done.

## Principles

1. **Outcome, not activity.** "Users can export CSV", not "work on export".
2. **Done is observable.** A test passes, a screen shows X, or a command returns Y.
3. **Ask only what changes the approach.** Everything else gets a stated default.
4. **Non-goals are scope.** Saying what you won't do prevents creep.
5. **Conservative under doubt.** When two readings remain, pick the one that changes less and is easier to undo, and say so.

## Shape

```
Goal:        <one outcome sentence>
Done when:   <2–5 observable checks>
Constraints: <stack, files, perf numbers, compatibility, deadline, budget>
Non-goals:   <what we won't do this time>
Assumptions: <defaults chosen, each reversible>
Questions:   <only those that change the approach, max 3>
```

## Sharpening moves

| Dull | Sharp |
|---|---|
| "make it fast" | "p95 under 200ms on the /search endpoint with 10k rows" |
| "clean up the code" | "split `orders.ts` (1,400 lines) by responsibility; no behavior change; tests stay green" |
| "improve the UI" | "checkout fits one mobile screen at 375px; primary button visible without scrolling" |
| "add auth" | "email+password login, sessions 30 days, protected /app routes; OAuth is a non-goal" |
| "fix the bug" | "refund of exactly the captured amount succeeds (BR-04); regression test added" |
| "robust", "scalable", "clean" | a number, a test or a named failure case, or delete the word |

## Procedure

1. Restate the request in one line in your own words.
2. Find the vague words: adjectives, "etc.", "and so on", "handle", "support", "improve".
3. Replace each with a number, a test, an example or a non-goal.
4. Find the decision points where different answers mean different work, and keep those as questions.
5. Give a default for every other unknown, and list it under Assumptions.
6. If the sharpened version changes the meaning, confirm it with the user; otherwise proceed.

## Specialized rules

- **Before delegating,** every brief goes through this shape (see `scico-mode`, `references/delegating.md`).
- **For business features,** done-checks reference BR IDs (`model-the-business`).
- **For UI,** done-checks include widths (375 / 768 / 1280) and states (empty, error, loading).
- **For perf,** state the metric, percentile, dataset and environment.
- Batch questions into one message. Never drip them one by one.

## Edge cases

| Situation | Do |
|---|---|
| User says "you decide" | Decide, write it under Assumptions, and proceed |
| Request is actually several requests | Split them; sharpen each; propose an order |
| Request conflicts with a business rule | Point out the conflict; the rule stands until the user changes it |
| Already sharp | Don't add ceremony; restate it in one line and go |
| Goal is exploratory ("look into X") | Done = a written answer to specific questions; list them |

## Done when

A stranger could do the work and check it without asking you anything.
