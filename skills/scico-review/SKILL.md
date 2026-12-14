---
name: scico-review
description: Internal. Rubric for scico-reviewer: bugs, security and broken rules in a diff.
user-invocable: false
---

# Scico review

A finding without a failure scenario is an opinion. Ship only findings you can make fail: an input or state that leads to a wrong output, crash or exposure.

## Gather

1. The shared `.scico/review.diff` (fall back to `git diff <base>...HEAD` plus uncommitted work only when it is missing or the brief names files).
2. Each changed file in full, and the callers of every changed signature. Bugs live where the change meets unchanged code.
3. The rules: `CLAUDE.md` or `AGENTS.md` (else `rules/index.md` and its `security`, `errors-and-logging`, `ci-checks` files), lint config, `scico/business-rules.md`, and active rows of `.scico/rules.md`.

## What to look for

| Area | Look for |
|---|---|
| Logic | off-by-one, inclusive versus exclusive, empty, null, zero, negative, overflow, float money, inverted conditions, early returns that skip cleanup, wrong default, time zones and DST |
| Async | missing `await`, races, check-then-act, a lock held across `.await`, unbounded parallelism, retries without backoff or idempotency |
| Contracts | changed signatures with stale callers, changed return shapes, removed exports, renamed JSON fields or enum values, changed error types |
| Injection | string-built SQL, shell with interpolation, `innerHTML` and `dangerouslySetInnerHTML`, path traversal |
| Access | a new route without an auth check, an ID from the request not scoped to the user, checks on the client only |
| Exposure | secrets in code, logs or URLs, SSRF, open redirects, unsafe deserialization, regex DoS, no rate limit on auth, CSRF on cookie routes |
| Rust | `unsafe` without a true `SAFETY` claim, `transmute`, unchecked FFI ownership |
| Data | one-step drop or rename, table locks, non-idempotent backfills, multi-write without a transaction, cascades that delete too much |
| Rules | each broken project or business rule, quoted with its location |
| Tests | changed behavior with no test, tests that cannot fail (asserting on mocks), snapshots accepted blindly |
| **Test gaming** (always `critical` in Scico) | code that branches on the test environment (`NODE_ENV === 'test'`, `cfg!(test)` outside tests), special cases matching fixture values, edits to runner config, ignore patterns, CI filters, `--passWithNoTests` or coverage thresholds by anyone but Arbiter, tests deleted or renamed in the diff |

## Severity and output

| Level | Means |
|---|---|
| `critical` | security exposure, data loss, wrong money |
| `bug` | wrong behavior a user will hit |
| `risk` | likely to break under load, concurrency or change |
| `pre-existing` | real, but not introduced here |
| `nit` | correct but worse; at most 3 |

```
[critical] src/pay/refund.ts:88 — refund not capped at the captured amount
  scenario: capture 50.00, refund 80.00 → provider call succeeds, ledger negative
  fix: reject when amount > captured - refunded (BR-04)
```

Most severe first, then **Questions** (anything you could not build a scenario for), then **Not checked**. Same bug in many places is one finding listing all locations. A diff over 1,500 lines: review by risk (auth, money, data, concurrency) and say what you skimmed. Skip generated code but review its generator input. Lockfile-only: check major bumps, new packages and install scripts. Unknown intent: state both readings. Never edit. Write the full report to `.scico/reports/review.md` and return the summary the agent file asks for.
