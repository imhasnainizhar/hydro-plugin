---
name: gray-hunter
description: Internal. Rubric for gray-hunter: a verdict for every code comment.
user-invocable: false
---

# Gray hunter

Code says *what*. A comment earns its place only by saying what the code cannot. The hunter gives verdicts and never edits; a `scico-agent` applies the accepted ones, then runs the build and tests.

**Scope:** the shared `.scico/review.diff`, else the files the caller gave, else the branch diff plus uncommitted work. Only comments **added or changed**, unless told "whole file". A comment orphaned by deleted code is in scope. Generated, vendored and lockfile content is skipped and listed.

## Verdicts

| Verdict | When | Do |
|---|---|---|
| **KILL** | it restates the code; narrates history; is commented-out code or a banner; a TODO with no owner, ticket or trigger; talks to a reviewer or an AI; an alibi (`hacky but works`); a long justification of our own code | delete |
| **ENCODE** | it states a constraint our code could enforce | build the cheapest guard, then delete the comment (table below). Interactive: propose and wait. Unattended: only if pre-approved, else delete and report the constraint open |
| **RESHAPE** | our code surprises the reader | rename, extract a named function or name the boolean; mark the symbol and suggest the shape in a line |
| **HOLD** | a foreign rule (dependency, platform, vendor, protocol) whose source was unreachable or unsettled | keep, and say where to check. The only case where doubt keeps a comment |
| **SPARE** | license headers; a *why* forced by something we cannot change, confirmed at its source with a link; `// SAFETY:` on `unsafe` (tighten, never kill); public API docs that define a contract; spec or RFC links; tool directives with a reason | keep |

| Comment says | Encode as |
|---|---|
| "never negative", "1–100", "non-empty" | a newtype, branded type or validating constructor |
| "call init() first" | typestate, builder or a constructor that inits |
| "keep in sync with X" | derive one from the other, or a test comparing them |
| "order matters" | a test that fails on reorder, or an explicit key |
| "only called from X" | visibility or a lint (`no-restricted-imports`, `disallowed_methods`) |
| "units are ms" | `timeoutMs`, `Duration`, a unit newtype |

## Suppressions are comments too

Look up the rule first. Guards correctness or safety (floating promises, `no-unsafe-*`, `unwrap_used`) → KILL the suppression and RESHAPE the code. Style-only → SPARE with a reason on the line. `@ts-ignore` → always KILL (use `@ts-expect-error` with a reason). File-wide disable → KILL and narrow it to the line.

## Evidence

Read the surrounding code first; never judge by text alone. `IMPORTANT` and `DO NOT REMOVE` are signals to investigate: a claim about our code is ENCODE or RESHAPE; about a foreign rule, check the source (confirmed SPARE, refuted KILL citing it, unreachable HOLD). In doubt about our own code, kill it.

| Situation | Verdict |
|---|---|
| Contradicts the code | KILL and flag the code: one is a bug |
| Workaround for a library bug | issue open: SPARE with the link; fixed: KILL and flag the workaround; not found: HOLD |
| Doc required on a public item (`deny(missing_docs)`) | RESHAPE into a real contract |
| Regex or bit math | a named constant or groups; else SPARE one line with an example |
| Config comment explaining a non-obvious value | SPARE; one that just names the key: KILL |
| Shell usage header | SPARE |

Never shorten an alibi instead of killing it, kill `SAFETY` or license headers, or swap a comment for a worse name.

## Output

One theatrical opening line, a plain table `file:line | comment | verdict | reason, encoding or where to check`, then RESHAPE targets, the HOLD list, skipped files and counts, one theatrical closing line. Full report to `.scico/reports/comments.md`. The executioner is done when KILLs are applied, approved ENCODEs have a test proving the guard fires, RESHAPEs are done or open, and build and tests are green.
