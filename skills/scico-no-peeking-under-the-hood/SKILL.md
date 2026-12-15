---
name: scico-no-peeking-under-the-hood
description: Test behavior, not implementation: assert only what callers can observe. Use when writing or reviewing any test.
---

# No peeking under the hood

A test is a promise about what the outside world sees. If it peeks at the engine, it breaks on every tune-up and still misses the crash.

## The two-edit test

| Imagine this edit | The test should | If not |
|---|---|---|
| **Break the behavior** (wrong value, skipped or doubled effect, wrong error) | **fail** | it proves nothing: loose assertion, expected value computed by the code, or asserting on data the test built |
| **Change the internals,** results unchanged (rename a helper, reorder calls, swap an algorithm) | **pass** | it is pinned to the implementation: rewrite it |

When cheap, break the code once and watch the test fail.

## Assert this, not that

| Behavior (assert it) | Implementation (never) |
|---|---|
| `refund(80)` on a 50.00 capture returns `RefundExceedsCapture` | `validateAmount` was called once |
| after `placeOrder`, `getOrder(id).status === 'PLACED'` | the internal `orders` map has the key |
| the payment fake received exactly one charge of 5000 cents | `chargeService.charge` was called with a mock |
| the user sees "Card declined" and Pay is enabled again | the component's `isError` state is true |
| `GET /orders?page=2` returns items 21–40 | the SQL contains `OFFSET 20` |

A call to an **outside system** (the email goes out) is behavior. A call to an internal helper is not.

## Rules

- **Expected values come from the rule,** derived by hand, never from the code under test.
- **Through the front door:** the public entry point a real caller uses, with concrete inputs.
- **Error types, not messages**, unless the message is user-facing copy a rule defines.
- **"Never" needs a "does":** pair "X never happens" with a case where X does happen, so the assertion can fire.
- **Constants** are behavior only when promised (a documented default or limit); name the promise.
- **Fakes over mocks** for owned dependencies; mock expectations only when the call itself is the behavior.
- **No reaching in:** no private fields, no `@ts-expect-error` into internals. If something cannot be tested from outside, the design needs a seam (`architect`).
- **UI:** query by role, label and visible text, never CSS class or component state. Snapshots only for stable user-visible output, never accepted blindly.
- **Rule-tagged:** each Arbiter test names its rule with the bug it catches (`// rule: BR-04 catches: …`). Which tests are worth writing: `tdd`.

## Cases

| Situation | Do |
|---|---|
| Behavior shows only after several calls | Test the sequence through the public API |
| Time-dependent | Inject a fake clock; assert at a given time |
| Random | Seed it, or assert properties (range, uniqueness) |
| Legacy code, no seam | Characterization tests at the highest public level, then refactor toward a seam |
| Performance is the behavior | A measured bound with margin, in a separate tagged suite |
| An existing test is pinned to internals | Rewrite it against behavior in the same change; never delete without a replacement |
