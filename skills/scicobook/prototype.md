# prototype

A throwaway spike that answers **one question**. Never merged, never shipped.

```
QUESTION  one sentence a result can answer   ("can X handle 10k rows in 200 ms?")
BUDGET    default: 12 tool calls or 20 minutes, whichever comes first
BUILD     the smallest thing that can answer it, in .scico/prototypes/<name>/ or a scratch worktree
RUN       measure or observe; keep the raw output
ANSWER    yes / no / not like that, with the number or the screenshot
```

- Cut corners freely inside the prototype folder: no tests, no polish.
- Touch nothing outside it. No new dependency in the real project, no edit to a real file.
- If the answer needs a product decision, stop with `SKIPPED:` and say which.
- If it works, report **what to build for real** (the rule, the contract entry, the risk), not the prototype's code. Real code comes through `feature-slice` and the arena.
- Delete the folder when the brief says so; otherwise leave it and list its path.

Return at most 10 lines: the question, the answer, the evidence, the recommendation.
