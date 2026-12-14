---
name: figure-it-out
description: Make something work when no documentation, hint or known path exists. Probe, experiment, prove it works.
---

# Figure it out

Nobody has written down how. You find a way, make it work, and prove it. Not for bugs (`interrogate`) and not for learning a subsystem (`recall`, then `explorer`).

```
GOAL ─► what would "works" look like, checkable by a command or an observation?
  │
PROBE ─► what exists: --help, source, env, error text, a minimal run, a sibling that already works
  │
TRY  ─► smallest attempt that could succeed ──► result?
  │          ├─ works ─► prove it (below) ─► STOP
  │          └─ fails ─► read the failure as data ─► next smallest attempt
  │
STUCK? ─► after 3 failed attempts: change the angle (another tool, another layer, bisect a working example), not the same attempt harder
```

## Method

1. **Define done** as an observable: the command prints X, the file contains Y, the request returns 200 with Z.
2. **Facts and guesses live in two lists.** A guess moves to facts only after a run.
3. **Probe before you build.** Run it, `--help` it, read the one function that matters, find the nearest thing that already works and copy its shape. Cheap reads beat long reasoning.
4. **One variable per attempt**, reversible, original value noted. Prefer primary sources (code, official docs) over memory and blog posts.
5. **A surprise stops you.** Explain it before the next attempt.
6. **Prove it** by running the result from a clean state, not by trusting the last attempt's log.

## Budget and ending

| Situation | Do |
|---|---|
| Works and proven | Report the working steps as a recipe someone can rerun, the evidence, and what stays unknown |
| 8 attempts or the time-box spent without success | Report what you ruled out, what you know, and the next angle; do not keep guessing |
| The only way forward needs a credential, a purchase or a decision | Stop and say exactly what is needed |
| It turns out to be a defect | Hand over to `interrogate` |
| Several ways all work | Report them with trade-offs; Captain or the user picks |

Never reason for 20 turns when a five-second command settles it. Never report the first plausible success without running it.
