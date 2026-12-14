---
description: Scico is a Claude Code plugin where an orchestrator, an independent test writer and parallel builders ship code that passes tests its authors did not write.
---

# Scico

Scico is a Claude Code plugin that runs a team of agents in **Scico mode**. Business rules come first. An independent agent writes the tests. Code counts as done only when it passes tests its authors didn't write.

| You get | How |
|---|---|
| A main chat that decides instead of coding | **Chief** orchestrates and delegates; its context stays for decisions |
| Tests nobody can bend | **Co-Chief** writes them from the rules; hooks block, revert and gate any edit by the builders |
| Builders that work in parallel | **scico-agents** each own a slice; `scico-swarm` fans out automatically |
| Decisions that don't fade | A verbatim ledger, a `scico/` folder of small named files, and a `rules/` folder for coding rules |
| An extra layer for critical work | **Consensus mode**: two independent reviewers must approve before anything ships |
| Design that asks before it draws | Six UI skills: goal, taste, a few options, feedback loop, then code |

{% hint style="info" %}
The core rule: **code is done when it passes tests its authors didn't write.** Everything in Scico exists to make that enforceable.
{% endhint %}

## Where to start

1. [Install](getting-started/install.md) and run the [quickstart](getting-started/quickstart.md).
2. Read [the cycle](concepts/the-cycle.md) once; everything else hangs off it.
3. Copy an [example](examples/coupon-feature.md) that looks like your work.

## The one-minute picture

```
you ─► Chief (orchestrator) ─► Co-Chief (tests + benches)
          │
          ├─► scico-agent × N (build, parallel)
          ├─► scico-reviewer + gray-hunter, then scico-quality-reviewer (optional)
          └─► consensus-reviewer × 2   (only after /scico-consensus)
```

The source and the plugin's own docs live in the repository README; this book is the long-form guide.
