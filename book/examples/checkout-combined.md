---
description: Scico mode, consensus, swarm and design skills on one checkout flow.
---

# Example: everything together, a checkout flow

{% hint style="info" %}
Illustrative. A payment UI needs design, behavior rules, parallel builders and consensus.
{% endhint %}

> **You:** `/scico-consensus` then `/scico-mode` Build a checkout: cart summary, coupon field, card payment, confirmation. It has to look calm and trustworthy.

## Order of work

| Step | What |
|---|---|
| Start | consensus on; mode on; Co-Chief provisioned; `rules/` recommended if no `CLAUDE.md` |
| Phase 1: rules | Chief files `BR` (coupon, totals, retries), `BH` ("the confirmation shows the amount charged"), `NF` (p95 under 300 ms, WCAG AA) in `scico/`; numbers into `benchmarks.md` |
| Design | Chief routes to `design` for the look: interview, three directions, `MASTER.md`, `motion` Part 1. Outcome is a `D-xx` row pointing at `MASTER.md` |
| Phase 2: tests | Co-Chief challenges, then writes behavior tests and a latency bench from `P-01` |
| Phase 3: build | three slices (`pricing`, `payment`, `checkout-ui`): disjoint files, so `scico-swarm` runs them in parallel. The UI agent builds with `design-to-code` from `MASTER.md` |
| Phase 4 to 7 | verdict, upstream sync, `scico-reviewer` + `gray-hunter`, optional quality review, gate |
| Phase 8 | commit; two fresh `consensus-reviewer` agents on the diff; ship only after both approve |

## Why each piece is there

- **Ledger and `scico/`** keep "coupon codes are case-insensitive" alive across a long design discussion.
- **Co-Chief** tests `BH-02` and the accessibility bar without seeing how the UI was built.
- **The swarm** makes three slices take the time of one.
- **Design skills** decide how it looks *once*, in `MASTER.md`, so builders don't improvise tokens.
- **Consensus** is on the payment slice, where a wrong total costs real money.

## What stays with you

Accepting rules, deciding ⚑ items, confirming `ASSUMED` rules, and asking for the push or PR.
