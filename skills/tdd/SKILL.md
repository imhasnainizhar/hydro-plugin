---
name: tdd
description: Test-driven development for Chief and every delegate. Write one failing test, watch it fail for the right reason, write the smallest code that passes, refactor while green, and repeat. Includes an edge-case sweep that finds the cases a rule implies, rules for test design, doubles, bug repros, legacy code, and how TDD fits the Co-Chief arena, including where newly found edge cases go. Use when the user asks for TDD, or when the target is cheap and obvious (pure logic, parsers, business rules, bug fixes).
---

# TDD

Tests drive the design: the test is the first caller of the code, so awkward tests reveal awkward APIs early.

## Principles

1. **Red for the right reason.** A test that fails on an import or compile error hasn't tested anything yet.
2. **Smallest green.** Write just enough code to pass. Faking the answer is fine if the next test will force the real one.
3. **Refactor only on green.** Structure changes happen with every test passing, and you rerun after each one.
4. **Behavior, not implementation.** Test through the public interface, and assert on outcomes.
5. **One behavior per test.** One reason to fail.

## Cycle

1. **List** the behaviors to cover as a checklist: the happy path, then everything the edge-case sweep (below) turns up.
2. **Red:** pick the simplest one and write the test. Run it and read the failure message. Is it the expected assertion?
3. **Green:** write the minimum code. Run *all* tests.
4. **Refactor:** remove duplication and improve names in the code *and* the tests. Run again.
5. Tick the item off, and add any new behaviors you discovered to the list. Repeat. Under Scico, a discovered case that changes what a rule promises is not yours to list: see "Edge cases found while building".

## Edge-case sweep

Edge cases are found by walking a fixed list, not by inspiration. For each rule or behavior, go down the table and write every case that applies as a test, or one line on why the row doesn't apply.

| Look at | Cases to write |
|---|---|
| **Numbers and limits** | at, just below and just above each limit; 0, 1, max, max+1; negative; inclusive vs exclusive exactly as the rule words it |
| **Collections and text** | empty, one, many, the maximum size; duplicates; ordering; whitespace, case, Unicode (accents, emoji, right-to-left), very long input |
| **Missing and malformed** | absent, null, wrong type, wrong format, extra unknown fields |
| **States** | every allowed transition once; every transition **not** listed is rejected; the same transition twice |
| **Time** | exactly at a deadline; one unit before and after; time zone of the rule; a daylight-saving change; leap day; clock skew between sources |
| **Money** | the rounding mode at half a unit; currency mismatch; fee/tax/discount order; totals that would go negative |
| **Permissions** | every role × action cell, especially "forbidden even for admin"; acting on someone else's object |
| **Repeats and races** | a duplicate or retried request (idempotency); two actors at once on the same object; a request arriving after the object changed |
| **Failures** | each dependency failing, timing out or answering slowly; partial failure halfway through; what is left behind |
| **Precedence** | two rules that both apply; the precedence rule decides, and a test proves it |

Every rule ends with at least three kinds of test:
- **happy:** the normal case works.
- **boundary:** a limit, size or time edge behaves exactly as worded.
- **forbidden:** what must never happen is rejected.

When a kind truly does not exist for a rule, say so with a reason instead of skipping it silently (the tag format is in "In the Scico cycle").

## Test design rules

- **Name the behavior:** `rejects_refund_above_captured_amount`, not `test_refund_2`.
- **Arrange / Act / Assert**, with one Act per test.
- **Deterministic:** fake the clock, seed randomness, and use no real network. Use real time zones only in tests about time zones.
- **Fast:** unit tests run in milliseconds. Slow integration tests are tagged and kept separate.
- **Independent:** no ordering between tests, and no shared mutable fixtures.
- **Readable failures:** prefer specific matchers (`toEqual`, `assert_eq!`) over boolean asserts.
- **Boundaries:** test at, just below and just above each limit; the edge-case sweep above lists the rest.

## Test doubles

| Double | Use for |
|---|---|
| Fake (in-memory repo, fake clock) | your own dependencies at the boundary; preferred |
| Stub | fixed answers from slow or external systems |
| Mock (expects calls) | only when the call itself *is* the behavior (an email was sent, a webhook fired) |

Never mock the unit under test, and never mock types you don't own when a fake or a thin adapter would do.

## Specialized cases

- **Bug fix:** the first test reproduces the bug and fails. Then fix it. The test stays as a regression guard.
- **Legacy code without tests:** write characterization tests that pin current behavior first, then change it.
- **UI:** test behavior through accessible queries (role, label), not CSS classes or snapshots of whole trees.
- **Property-based:** for parsers, serializers and math, add property tests (round-trip, invariants) next to the examples.
- **Async:** await everything. Test timeouts and cancellation explicitly. Use fake timers instead of sleeping.

## In the Scico cycle

TDD is how Co-Chief prepares the tests and how scico-agents build in phases 2 and 3 of `/scico-mode`. Two loops run together:
- **Outer loop:** Co-Chief's behavior tests for a rule are already red against the interface stubs. Pick one and replace its stub's `NotImplemented` with the smallest real code that passes.
- **Inner loop:** for the internals that need it (parsers, helpers, adapters), write your own red → green → refactor tests.

The interface stub is the arena's version of "red for the right reason": Chief writes it so Co-Chief's first failures are assertions, and Co-Chief's recorded red witness is the proof each test bites. Never write competing versions of Co-Chief's tests. All tests, inner and outer, follow `scico-no-peeking-under-the-hood`.

Co-Chief tags each rule test with its kind, and `scico_arena.py coverage` turns the gate RED for any `BR` missing one:

```
// rule: BR-04 [happy]
// rule: BR-04 [boundary, forbidden]       one test can carry two kinds
// rule: BR-05 [boundary n/a: codes have no length limit]
```

An `n/a` needs a reason after the colon, and the gate lists every `n/a` for the user to agree with. `BH` and `NF` tests need no kind.

### Edge cases found while building

The inner loop is for internals. When Chief or a scico-agent finds a case that changes what a rule promises (a partial refund, a second coupon, a deadline at midnight), do not write the test yourself and do not quietly pick a behavior:

1. Stop that item and write the case as a proposed rule or rule change: the input, what should happen, and which rule it touches.
2. Delegates report it to Chief under `Open`; Chief takes it to the user (`model-the-business`), then Co-Chief (CHALLENGE, then BENCHMARK).
3. Code against it only once Co-Chief's test exists and is red.

A case that only affects internals (a parser's escaping, a helper's empty input) stays in the inner loop as your own test. After any refactor, everything reruns, and a GREEN verdict on a rule is invalid until it does.

## Edge cases

| Situation | Do |
|---|---|
| Test passes immediately | Suspect it: break the code on purpose to confirm the test bites |
| Hard to test | Design smell; extract pure logic from I/O, then test that |
| Need to change many tests for one refactor | They test implementation; rewrite them against behavior |
| Flaky test | Never ignore it; fix the nondeterminism (time, order, async) or delete it |
| Exploring an unknown API | Spike without tests, throw it away, then TDD the real thing |
| Found a rule-level edge case mid-build | Propose it as a rule change; Co-Chief tests it (see "Edge cases found while building") |
| Sweep turns up dozens of cases for one rule | Keep one test per distinct outcome; cases with the same outcome become one table-driven test |

## Done when

The edge-case sweep has been walked for every rule, every listed behavior has a test that was seen failing, all tests pass, and the code has no untested branch that a rule depends on.
