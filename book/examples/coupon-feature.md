---
description: A walkthrough of Scico mode on a small feature.
---

# Example: a coupon feature with Scico mode

{% hint style="info" %}
Illustrative transcript, shortened. Names and numbers are made up.
{% endhint %}

## 1. Start

> **You:** `/scico-mode` I want discount coupons for my shop. Customers type a code at checkout.

> **Chief:** Scico is on. I'm Chief; Co-Chief is on standby. No `CLAUDE.md` or `AGENTS.md` here: want me to keep coding rules in small files under `rules/`? Now the first rules, with my defaults:
> 1. Percent-off only, or fixed amounts too? *(default: both)*
> 2. One coupon per order? *(default: yes)*
> 3. Are codes case-sensitive? *(default: no)*

> **You:** Percent only for now. One per order. Case-insensitive. And yes to the rules folder, but use pnpm and no new dependencies without asking.

Chief appends four verbatim ledger rows (`U-01`..`U-04`), writes `BR-01..BR-03` into `scico/business-rules.md`, files "percent only" as an `S-01` limit in `scope-and-constraints.md`, and, after your yes, creates `rules/` from your lint and CI config.

## 2. Tests

Chief sends Co-Chief a briefing of pointers:

```
MODE: CHALLENGE
Batch: BR-01..BR-03
Read: scico/index.md, business-rules.md, glossary.md; rules/testing.md, rules/ci-checks.md
Ledger: U-01..U-04
```

Co-Chief objects: "BR-02 doesn't say what happens when a second code is applied. Replace or reject?" You answer "reject"; Chief edits the row (`Rev` 2) and tells Co-Chief under *Changed*. A scico-agent writes `NotImplemented` stubs from the contract. Co-Chief writes happy, boundary and forbidden tests per rule, sees each fail on an assertion, and the files are sealed.

## 3. Build

Two independent slices (`coupon-validation`, `cart-total`), so Chief runs `scico-swarm` and says so. Each scico-agent reads its `scico/` and `rules/` files, builds until Co-Chief's tests pass, and reports:

```
Goal: coupon validation
Changed: src/cart/coupon.ts, src/cart/coupon.test.ts
Verified: pnpm test -- coupon → 14 passed
Rules: BR-01 GREEN, BR-02 GREEN
Open: none
```

## 4. Verdict, sync, review

Co-Chief returns `rule → tests → GREEN`; Chief runs `verify`. A scico-agent merges `main` into your branch, resolves one conflict, reruns the suite. `scico-reviewer` finds that a coupon applied twice from two tabs isn't covered: an **edge** finding. Chief adds `BR-04`, Co-Chief writes the failing test, a scico-agent fixes it.

## 5. Done

`scico_arena.py gate` is green. You get the summary and a notification, plus a ⚑ on any `ASSUMED` rule to confirm. Nothing was pushed: shipping waits for you.

> **You:** skip the quality review next time.

Chief logs that in `recipe-pls`; phase 5c is skipped from then on.
