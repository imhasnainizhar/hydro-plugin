---
description: A consensus run where one reviewer blocks and new votes are needed.
---

# Example: a billing change with consensus

{% hint style="info" %}
Illustrative. Refund logic is exactly the kind of work consensus is for.
{% endhint %}

> **You:** `/scico-consensus` then `/scico-mode` Refunds must never exceed what was captured, even with partial captures and retries.

## What happens differently

1. Chief runs `scico_consensus.py on --base main --protect main,release` and confirms the hook said `ON`.
2. Phases 1 to 7 run as usual. Rules like `BR-07: total refunds on a payment never exceed its captured amount` get boundary and forbidden tests (capture 50, refund 30 + 30 must fail).
3. After the final gate, Chief **commits**, reruns `gate` at that commit, then spawns two fresh `consensus-reviewer` agents on different models.

## The briefs are deliberately thin

```
Base: main
Rules: scico/business-rules.md
Review HEAD against the base under consensus-protocol.
```

No summary of what changed, no mention of the other reviewer.

## The result

| Reviewer | Ballot |
|---|---|
| A | `APPROVE`: checked BR-07, retries, rounding; one question about currency exponent |
| B | `BLOCK`: `src/pay/refund.ts:88 \| capture 50, refund 80 via retry after timeout → ledger −30` |

`gh pr create` is still blocked. Chief agrees with B, adds the case as a rule, Co-Chief writes the failing test, a scico-agent fixes it, Chief commits. **That commit voids both votes.** Two new reviewers run.

If Chief had disputed B, a third fresh reviewer would get only the ballot id and finding and vote `RESOLVE ... UPHOLD` or `OVERTURN`. An upheld block Chief still disputes comes to you; only you can `overrule` it in your terminal.

## Shipping

With two approvals on the same head, no open block and a green gate, the PR you asked for goes through. The final summary lists every ballot (id, verdict, model) and every resolved block.
