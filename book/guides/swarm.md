---
description: Fan work out to parallel workers and merge it safely.
---

# Parallel work with scico-swarm

`scico-swarm` fans one goal out to several workers, drains them, merges the results and verifies the whole.

## Automatic in Scico mode

When a batch splits into **two or more independent slices** (disjoint files, no slice needs another's output), Chief runs the swarm without being asked and says: "Splitting into N parallel slices." You can also ask: "swarm this", "do these in parallel". Say "keep it sequential" and it will.

## Shapes

| Shape | Use for | Result |
|---|---|---|
| Partition | builds, migrations, audits, codemods | union of disjoint slices |
| Race | uncertain design, perf tuning | best by tests, then diff size, then quality |
| Gauntlet | pre-merge review | merged findings |
| Scout | "how does X work" | combined map |

## The split comes first

```
| slice   | owns (files)                       | rules / contract | rules files        | done when                    |
| refunds | src/pay/refund.ts (+ test)         | BR-04, IF-03     | rules/style.md     | BR-04 tests pass, lint clean |
| coupons | src/cart/coupon.ts (+ test)        | BR-01, BR-02     | rules/style.md     | BR-01/02 tests pass          |
```

No two rows share a file. Two to eight workers; more only if you ask. Races need an objective judge (tests, numbers) chosen before spawning. If slices turn out to depend on each other, the swarm stops and the rest is sequenced.
