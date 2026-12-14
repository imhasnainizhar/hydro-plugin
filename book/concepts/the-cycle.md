---
description: The eight-phase cycle from rules to final gate and consensus.
---

# The cycle

```
1 RULES ─► 2 TESTS ─► 3 BUILD ─► 4 VERDICT ─► 5 SYNC & REVIEW ─► 6 REFACTOR ─► 7 FINAL GATE ─► (8 CONSENSUS)
   ▲           ▲          ▲           │ red          │                  │ red           │ red
   │           └──────────┴───────────┴──────────────┴──── rule added or changed ───────┘
   └─ new requirement from you, at any time
```

| Phase | Who | What | Exit |
|---|---|---|---|
| 1 Rules | Chief + you | Business rules `BR-xx`, behaviors `BH-xx`, quality bars `NF-xx`, then data, glossary, limits, benchmark numbers, each in its own `scico/` file | you accept the batch |
| 2 Tests | Chief, Co-Chief, a scico-agent | `CHALLENGE` the rules; Chief writes the interface contract; a scico-agent writes `NotImplemented` stubs; `BENCHMARK`: Co-Chief writes red, sealed tests and benches | `coverage` clean |
| 3 Build | scico-agents | One agent per slice; independent slices run in parallel via `scico-swarm`, automatically | target tests pass |
| 4 Verdict | Co-Chief, Chief | Co-Chief reruns tests; Chief runs `verify` on the seal | every rule GREEN |
| 5 Sync & review | a scico-agent, then reviewers | **5a** merge upstream into the branch locally and rerun the suite; **5b** `scico-reviewer` + `gray-hunter`; **5c** `scico-quality-reviewer` (optional) | findings listed |
| 6 Refactor | Chief decides, scico-agents fix | Accept or reject each finding; any code change reruns the verdict | verdict GREEN again |
| 7 Final gate | all | `scico_arena.py gate`, Co-Chief verdict, the verify skill, the CI checks | done |
| 8 Consensus | 2 fresh reviewers | Only after `/scico-consensus`; see [Consensus mode](../guides/consensus.md) | quorum |

## Hard rules

- No code for a rule before its failing test exists.
- No review before the verdict is green.
- A rule added or changed goes back to phase 2; Co-Chief rewrites its tests, never Chief.
- **Stuck limit:** a rule still RED after 3 build cycles stops the loop; Chief investigates with `interrogate` and asks you.

{% hint style="success" %}
**Shipping is yours.** Syncing upstream into your branch is local. Pushing, opening or merging a PR happens only when you ask.
{% endhint %}

## Verdict states

`GREEN`, `RED`, `MISSING` (no test), `DEFERRED` (you postponed it), `DISPUTED` (open dispute). A feature is done when every rule is GREEN or DEFERRED and none is `OBSERVED` or `NEEDS-REVIEW`.
