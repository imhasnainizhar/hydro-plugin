---
name: tdd
description: Test-driven development for Chief and every delegate. Write one failing test, watch it fail for the right reason, write the smallest code that passes, refactor while green, and repeat. Includes rules for test design, doubles, bug repros, legacy code and how TDD fits the Co-Chief arena. Use when the user asks for TDD, or when the target is cheap and obvious (pure logic, parsers, business rules, bug fixes).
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

1. **List** the behaviors to cover as a checklist (happy path, boundaries, errors, forbidden cases).
2. **Red:** pick the simplest one and write the test. Run it and read the failure message. Is it the expected assertion?
3. **Green:** write the minimum code. Run *all* tests.
4. **Refactor:** remove duplication and improve names in the code *and* the tests. Run again.
5. Tick the item off, and add any new behaviors you discovered to the list. Repeat.

## Test design rules

- **Name the behavior:** `rejects_refund_above_captured_amount`, not `test_refund_2`.
- **Arrange / Act / Assert**, with one Act per test.
- **Deterministic:** fake the clock, seed randomness, and use no real network. Use real time zones only in tests about time zones.
- **Fast:** unit tests run in milliseconds. Slow integration tests are tagged and kept separate.
- **Independent:** no ordering between tests, and no shared mutable fixtures.
- **Readable failures:** prefer specific matchers (`toEqual`, `assert_eq!`) over boolean asserts.
- **Boundaries:** test at, just below and just above each limit (0, 1, max, max+1, empty, null).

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

## In the Hydro cycle

TDD is how Chief, hydro-agents and coders build in phase 3 of `/hydro`. Two loops run together:
- **Outer loop:** Co-Chief's behavior tests for a rule are already red against the interface stubs. Pick one and replace its stub's `NotImplemented` with the smallest real code that passes.
- **Inner loop:** for the internals that need it (parsers, helpers, adapters), write your own red → green → refactor tests.

The interface stub is the arena's version of "red for the right reason": Chief writes it so Co-Chief's first failures are assertions, and Co-Chief's recorded red witness is the proof each test bites. Never write competing versions of Co-Chief's tests. All tests, inner and outer, follow `hydro-no-peeking-under-the-hood`. After any refactor, everything reruns, and a GREEN verdict on a rule is invalid until it does.

## Edge cases

| Situation | Do |
|---|---|
| Test passes immediately | Suspect it: break the code on purpose to confirm the test bites |
| Hard to test | Design smell; extract pure logic from I/O, then test that |
| Need to change many tests for one refactor | They test implementation; rewrite them against behavior |
| Flaky test | Never ignore it; fix the nondeterminism (time, order, async) or delete it |
| Exploring an unknown API | Spike without tests, throw it away, then TDD the real thing |

## Done when

Every listed behavior has a test that was seen failing, all tests pass, and the code has no untested branch that a rule depends on.
