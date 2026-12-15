---
name: tdd
description: Test-driven development with a test budget. Red for the right reason, smallest green, few tests that matter. Use when writing or planning tests.
---

# TDD

Make the broken or wanted behavior executable before you change production code, then write the smallest code that passes. Adapted from poteto's pstack `tdd`, with a test budget and an edge-case sweep.

## The loop

1. **List** the behaviors, then walk the sweep below for the ones that apply.
2. **Red.** Write the simplest test. Run it. Quote the failure content, not the assertion line: an exception, an empty result and the predicted mismatch all print red, and only the last proves the test measures the behavior. Failing on an import or compile error proves nothing.
3. **Green.** Smallest code that passes. Run the affected tests.
4. **Refactor** on green only; rerun after each step.
5. Report the failing-before evidence and the passing-after run.

## The test budget

Tests that matter, not tests that count. Ask of each test: *what real bug would this catch that no other test catches?* No answer, no test.

| Work | Budget |
|---|---|
| A `BR` rule | a **happy**, a **boundary** and a **forbidden** test. One test may carry two kinds. Variants of one outcome become one table-driven test |
| A `BH` behavior | 1–2 |
| An `NF` bar | one bench or check with the stated load and threshold |
| A bug fix with no rule | one regression test, or a repro script when a test needs heavy harness |
| Config, docs, styling, rename, type-only or generated-code change | none; the existing suite is the check |
| Internals of a slice | only what the public behavior tests cannot reach, and few |

Never test: getters and setters, constants, framework or library behavior, what the type checker already proves, private helpers by name, log lines, a pass-through wrapper, or the same case with other literals. Prefer no new test over a bad one: a bad test mostly tests mocks, mirrors the implementation, depends on timing or global state, or would be deleted right after proving the fix. **Three tests is the most any rule gets** (`gate` fails above it). Anything the budget cannot hold means the rule is really two rules: report that, never add a fourth test. Write no test that checks only a mock, a constant, a mirror of the code or what no user could observe.

## Edge-case sweep

A fixed list, not inspiration. For each rule, find the rows that apply and pick the cases that fill the budget: the sharpest boundary and the most likely forbidden case. One table-driven test may cover several cases of one outcome. A distinct outcome the budget cannot hold is a sign the rule is really two: report it as a rule gap, never as an extra test.

| Look at | Cases |
|---|---|
| Numbers and limits | at, just below and above each limit; 0, 1, max, max+1; negative; inclusive versus exclusive as the rule words it |
| Collections and text | empty, one, many; duplicates; order; whitespace, case, Unicode, very long |
| Missing and malformed | absent, null, wrong type or format, unknown fields |
| States | each allowed transition once; every unlisted transition rejected; the same transition twice |
| Time | exactly at a deadline; one unit either side; the rule's time zone; DST; leap day; clock skew |
| Money | rounding at half a unit; currency mismatch; fee, tax, discount order; totals going negative |
| Permissions | every role × action cell, especially "forbidden even for admin"; someone else's object |
| Repeats and races | a retried request; two actors at once; a request after the object changed |
| Failures | each dependency failing, timing out, slow; partial failure and what it leaves behind |
| Precedence | two rules that both apply: the precedence rule decides, and a test proves it |

A row the rules cannot answer ("what happens at exactly midnight?") is a **rule gap**, not a test to guess.

## Test design

- Name the behavior: `rejects_refund_above_captured_amount`.
- Arrange, Act, Assert; one Act. Deterministic (fake clock, seeded random, no network), fast, independent.
- Specific matchers over boolean asserts, so failures read.
- Doubles: a fake for your own boundary; a stub for slow or external answers; a mock only when the call *is* the behavior (an email sent). Never mock the unit under test.
- Bug fix: the first test reproduces the bug and fails; it stays as the guard. Legacy code: pin current behavior first. UI: accessible queries, not CSS classes. Parsers and math: add round-trip or invariant properties.
- A test that passes at once is suspect: break the code on purpose to see it bite. Flaky is never green. Hard to test means extract pure logic from I/O.

## In a Scico cycle

Arbiter writes the rule tests; scico-agents make them pass and write only inner tests for internals. Tag each rule test so `scico_arena.py coverage` can check it:

```
// rule: BR-04 [happy]
// rule: BR-04 [boundary, forbidden]
// rule: BR-05 [boundary n/a: codes have no length limit]
// behavior: BH-02 …      // nfr: NF-01 …
```

An `n/a` needs a reason; the full-suite check shows it to the user. Rust: assert on the returned `Result` or value, never `#[should_panic]`, which a `todo!()` stub passes. A case that changes what a rule promises is never tested on the spot: a scico-agent reports it as `EDGE:` (`scico-agent` skill).

Done when every applicable sweep row was used or reported as a gap, every test was seen failing first, the affected tests pass, and no rule-dependent branch is untested.
