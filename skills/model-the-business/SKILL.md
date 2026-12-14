---
name: model-the-business
description: Plan and define business rules with the user, covering actors, entities, states, flows, invariants, limits and exceptions, and write them as numbered, testable rules (BR-xx) with a glossary and open questions. This is the contract Co-Chief tests against. Use at the start of any feature with business logic, when requirements are vague, or when behavior is disputed.
---

# Model the Business

The rules file is the contract between the user, Chief and Co-Chief. If a behavior is not a rule, it is not guaranteed.

## Principles

1. **Testable or it isn't a rule.** Each rule names an actor, a condition and an observable outcome.
2. **Atomic.** One rule, one behavior. "And" in a rule usually means two rules.
3. **Forbidden cases are gold.** What must never happen produces the most valuable tests.
4. **The user decides, Chief proposes.** Offer a sensible default for every question so the user can just say yes.
5. **One word, one meaning.** The glossary is binding.

## Interview

Ask in small batches (3–5 questions), each with a proposed default:

| Area | Questions |
|---|---|
| Actors | Who does this? What roles and permissions exist? Is there an admin override? |
| Entities and states | What objects matter? What states can each be in? Which transitions are allowed? |
| Happy path | Step by step, what does a successful run look like? |
| Forbidden | What must never happen, even by an admin? |
| Limits | Amounts, quotas, rates, sizes, deadlines, time windows, currencies |
| Exceptions | Cancel, refund, retry, partial failure, dispute, expiry, manual fix |
| Time | Timezone of deadlines; what happens at exactly the boundary? |
| Ownership | Who is the source of truth for each fact? What if two sources disagree? |
| Audit | What must be logged or kept, and for how long? |
| Quality bars | How fast must it respond, and at what load? Who must be able to use it (keyboard, screen reader, contrast)? What must stay secret, and from whom? Write each bar with a number or a checkable standard, or leave it out |

## Rule format

`scico/business-rules.md`:

```
## Orders
BR-07  Actor: customer. When an order is SHIPPED, cancel is rejected; the customer may open a return instead.
BR-08  Actor: system. A return can be opened within 30 days of DELIVERED, measured in the store's timezone, inclusive.
```

- IDs are stable. Never renumber; deprecate with `~~BR-05~~ replaced by BR-12`.
- Group by entity or flow.
- Numbers carry units and inclusivity ("≤ 100 items", "within 30 days, inclusive").
- **Desired behaviors** (`BH-xx`) sit next to the rules: what a user or caller observes, such as screens, responses, messages and timings. Example: `BH-03  After a declined card, the user sees "Card declined" and can retry without re-entering the address.` - **Non-functional rules** (`NF-xx`) hold the quality bars: `NF-01  Applying a coupon responds in ≤ 300 ms at p95 with 50 concurrent users.` `NF-02  Checkout meets WCAG 2.2 AA (axe: zero serious violations).` A bar with no number or standard is an open question, not a rule.

Co-Chief tests all three kinds. Tag a rule's status on its own line after the ID, so the `coverage` script can read it: `BR-09  ASSUMED 2026-12-13: …`, `BR-10  OBSERVED: …`, `BR-11  DEFERRED by <user> 2026-12-13: …`, `BR-12  NEEDS-REVIEW: …`.

Sections: **Rules**, **Glossary**, **State diagrams** (`draw-it`), **Assumptions** (marked `ASSUMED`, with date), **Open questions**.

## Specialized rules

- **State machines:** for each entity with states, list every allowed transition. Any transition not listed is forbidden, and that is a rule too.
- **Money:** currency, rounding mode and the order of fees/taxes/discounts are explicit rules.
- **Permissions:** write them as a matrix (role × action) when there are 3 or more roles.
- **Conflicts:** when two rules can both apply, a precedence rule decides.
- **Idempotency:** for every action that can be retried, state what a duplicate request does.

## Edge cases

| Situation | Do |
|---|---|
| User says "just make it work like X app" | Extract the specific behaviors as rules and confirm each |
| User can't decide | Propose the safest default, mark it `ASSUMED`, and move on |
| Existing code, no rules | Write rules from the current behavior, mark them `OBSERVED`, and ask which are intended |
| Rule depends on law or regulation | Mark it `NEEDS-REVIEW`; never invent legal requirements. It blocks the final gate until the user confirms or defers it |
| Rule changes mid-build | Update the rule, log it in `recipe-pls`, and send it back to Co-Chief (CHALLENGE) |

## Done when

Every behavior in scope has a rule, every entity's transitions are listed, open questions are either answered or explicitly assumed, and Co-Chief's CHALLENGE returns no blocking objections. Hand off to `model-the-data`.
