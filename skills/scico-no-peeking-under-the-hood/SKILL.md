---
name: scico-no-peeking-under-the-hood
description: Test behavior, not implementation. Every test asserts only what users of the code can observe through its public interface (return values, errors, readable state, effects on outside systems), so it fails when behavior breaks and survives when internals change. Defines the two-edit test, what counts as behavior, how to derive expected values from rules, and how to fix pinned tests. Used by Co-Chief for every benchmark test, and by Chief and delegates for their own tests. Use whenever you write, change, keep or review a test.
---

# No Peeking Under the Hood

A test is a promise about what the outside world sees. If it peeks at the engine, it breaks on every tune-up and still misses the crash.

## Principles

1. **Observable only.** Assert what a user or caller can see: return values, thrown/returned error types, state they can read back through the public API, and effects on outside systems (DB rows, sent emails, HTTP calls out, files, UI on screen).
2. **Expected values come from the requirement,** never from the code under test.
3. **Through the front door.** Drive the code through its public interface with concrete inputs.
4. **Internals are free to change.** Private helpers, call order, intermediate data and class structure are implementation.

## The two-edit test

Judge every test by imagining two edits:

| Edit | Test should | If not |
|---|---|---|
| **Break the behavior** (a wrong value, a skipped or doubled effect, a wrong error) | **fail** | it proves nothing: loose assertion, expected value computed by the code, or asserting on data the test built itself |
| **Change the internals,** with all observable results kept (rename a helper, reorder calls, swap an algorithm) | **pass** | it is pinned to the implementation; rewrite it against behavior |

Keep tests that pass both checks; rewrite or delete the rest.

## Behavior vs implementation

| Behavior (assert it) | Implementation (don't) |
|---|---|
| `refund(80)` on a 50.00 capture returns `RefundExceedsCapture` | `validateAmount` was called once |
| after `placeOrder`, `getOrder(id).status === 'PLACED'` | the internal `orders` map has the key |
| the payment provider fake received exactly one charge of 5000 cents | `chargeService.charge` was called with a mock |
| the user sees "Card declined" and the Pay button is enabled again | the component's `isError` state is true |
| `GET /orders?page=2` returns items 21–40 | the SQL contains `OFFSET 20` |
| a documented default (`timeout = 30s`) | a private constant's value |

A call to an **outside system** is behavior (the email really goes out). A call to an **internal helper** is not.

## Specialized rules

- **Error types, not messages.** Assert the error type or code callers branch on. A message is behavior only if it is user-facing copy defined in a rule.
- **"Never" needs a "does".** Pair "X never happens" with a case where X does happen, so the assertion is proven able to fire.
- **Constants are behavior only when promised.** A documented default or limit is a promise; name that promise in the test.
- **Fakes over mocks.** Use in-memory fakes for owned dependencies and assert on their observable state. Use mock expectations only when the call itself is the behavior.
- **No reaching in.** No reading private fields, no `@ts-expect-error` to access internals, no testing private functions directly. If something can't be tested from outside, the design needs a seam (`architect`).
- **UI tests query like a user:** by role, label and visible text, never by CSS class, test IDs on internals, or component state.
- **Snapshots** only for stable, user-visible output (rendered email, CLI help), and never accepted blindly.
- **Rule-tagged.** In Scico, every Co-Chief test names its rule or behavior ID (`// rule: BR-04`, `// behavior: BH-02`).

## Procedure (writing or reviewing a test)

1. Name the rule or behavior it proves.
2. Pick the public entry point a real caller uses.
3. Choose a concrete input; derive the expected output by hand from the rule.
4. Assert only observable outcomes.
5. Run both imagined edits. When cheap, actually break the code once to watch the test fail.

## Edge cases

| Situation | Do |
|---|---|
| Behavior is only visible after several calls | Test the sequence through the public API (place → pay → get status) |
| Time-dependent behavior | Inject a fake clock; assert on the outcome at a given time |
| Randomness | Seed it, or assert on properties (range, uniqueness), not exact values |
| Legacy code with no public seam | Characterization tests at the highest public level, then refactor toward a seam |
| Performance is the behavior | Assert on a measured bound with margin, in a separate tagged suite |
| Existing test is pinned to internals | Rewrite it against behavior in the same change; never delete without a replacement |

## Done when

Every test fails on a behavior break, passes on an internals-only change, and names the rule or behavior it proves.
