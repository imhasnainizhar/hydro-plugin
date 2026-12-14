---
name: scico-review
description: Correctness and security review rubric for scico-reviewer. Checks a diff for logic bugs, broken contracts, security holes, data risks, broken project rules and missing tests. Every finding comes with a concrete failure scenario, and findings are ranked by severity. Use before merging, after a delegate finishes, or on "review this".
---

# Scico Review

A finding without a failure scenario is an opinion. Ship only findings you can make fail.

## Principles

1. **Read the whole file, not just the hunk.** Bugs live where the change meets the unchanged code.
2. **Prove it.** Each finding gives an input or state that leads to a wrong output, crash or exposure.
3. **Separate new from old.** Bugs the change introduced matter most; existing ones are labeled `pre-existing`.
4. **Rank honestly.** One real critical finding beats ten nits.

## Gather

1. Diff: `git diff <base>...HEAD` plus uncommitted work, or the files named.
2. For each changed file, read it in full, plus the callers of every changed signature (`git grep` or LSP references).
3. Project rules: CLAUDE.md, AGENTS.md (or, when neither exists, `rules/index.md` and the files it points you to: `security.md`, `errors-and-logging.md`, `ci-checks.md`), lint and tsconfig/clippy config, CONTRIBUTING, `scico/business-rules.md`, and the user's rules ledger `.scico/rules.md` (active rows only).

## Checklist

**Logic:** off-by-one errors, inclusive versus exclusive bounds, empty/null/zero/negative cases, integer overflow, float money, wrong operator precedence, inverted conditions, early returns that skip cleanup, unreachable branches, wrong default, timezones and DST, locale-dependent parsing.

**Async and concurrency:** floating promises, missing `await`, races on shared state, check-then-act (TOCTOU), lock held across `.await`, unbounded parallelism, missing cancellation, retry loops without backoff, non-idempotent retries.

**Contracts:** changed signatures with stale callers, changed return shapes, removed exports, changed error types, changed serialization (renamed JSON fields, enum values), API versioning.

**Security:**
- Injection: SQL (string-built queries), shell (`exec` with interpolation), HTML/XSS (`innerHTML`, `dangerouslySetInnerHTML`), template, LDAP, path traversal (`../` in user paths).
- AuthN/AuthZ: new route or handler without an auth check, IDOR (an ID from the request not scoped to the user), privilege checks on the client only.
- Secrets in code, logs or error messages; tokens in URLs.
- SSRF (fetching a user-supplied URL), open redirects, unsafe deserialization, prototype pollution, regex DoS, missing rate limits on auth endpoints, CSRF on state-changing cookie routes.
- Rust: `unsafe` without a valid `SAFETY` claim, `transmute`, unchecked FFI ownership.

**Data:** migrations that drop or rename columns in one step, lock big tables, or backfill non-idempotently; missing transaction around multi-write; cascade deletes that remove more than intended.

**Rules:** each broken project or business rule, quoted, with its location.

**Tests:** changed behavior with no test; tests that cannot fail (asserting on mocks, `expect(true)`); snapshot updates accepted blindly.

**Test gaming** (always `critical` in a Scico session): production code that branches on the test environment (`NODE_ENV === 'test'`, `process.env.VITEST`, `cfg!(test)` outside test modules, `if (isTest)`); special cases matching fixture values; changes to test-runner config, ignore patterns, CI test filters, `--passWithNoTests` or coverage thresholds by anyone but Co-Chief; tests deleted or renamed in the diff.

## Severity

| Level | Means |
|---|---|
| `critical` | security exposure, data loss or corruption, money wrong |
| `bug` | wrong behavior a user or caller will hit |
| `risk` | likely to break under load, concurrency or future change |
| `pre-existing` | real bug, not introduced by this change |
| `nit` | correct but worse; at most 3 nits per review |

## Edge cases

| Situation | Do |
|---|---|
| Can't build a failure scenario | Move it to **Questions**, not findings |
| Diff is huge (> 1,500 lines) | Review by risk: auth, money, data and concurrency first; state what was skimmed |
| Generated code in the diff | Skip it, but review the generator input |
| Lockfile-only change | Check for major bumps, new packages and install scripts |
| Fix depends on intent you can't know | State both readings and their consequences |
| Same bug in many places | One finding listing all locations |

## Output

```
[critical] src/pay/refund.ts:88 — refund amount not capped at captured amount
  scenario: capture 50.00, refund 80.00 → provider call succeeds, ledger negative
  fix: reject when amount > captured - refunded (BR-04)
```

Ranked most severe first. Then **Questions**, then **Not checked** (what you skipped and why). Never edit files. Chief copies each finding into `.scico/findings.md` with its severity, which the final gate reads.
