---
name: gray-hunter
description: Scico's only comment skill. Hunts code comments in a scope and gives each a verdict (KILL, ENCODE, RESHAPE, HOLD or SPARE), turning real constraints into types, tests or lint instead of prose. Used by the gray-hunter agent (read-only verdicts) and by Chief when applying them. Use after writing code, before a PR, or on "clean up comments".
---

# Gray Hunter

Code says *what*. A comment earns its place only by saying what the code cannot.

## Roles and scope

- **Hunter** (the `gray-hunter` agent) gives verdicts and never edits. **Executioner** (the caller; under Scico a `scico-agent` briefed by Chief, never Chief itself) applies the accepted verdicts, then runs the build and tests.
- Scope: the files or diff the caller gave; otherwise the diff against the base branch, including uncommitted work. Judge only comments **added or changed** in that scope, unless the caller says "whole file".
- Skip generated, vendored and lockfile content, and list it as skipped.
- A comment left behind after its code was deleted is in scope and dies.

## Verdicts

**KILL** (delete it):
- restates the code (`// increment i`, `/** Gets the name */` on `getName()`)
- narrates history (`// changed from X`, `// fixed bug`); git holds history
- commented-out code, banners and dividers in short files
- a TODO with no owner, ticket or trigger
- addresses a reviewer or an AI (`// as requested`, `// I added`)
- alibis (`// hacky but works`, `// fine for now`)
- long justifications of choices in **our own** code

**ENCODE** (enforce the constraint in structure, then delete the comment). Pick the cheapest guard that works:

| Comment says | Encode as |
|---|---|
| "never negative", "1–100", "non-empty" | newtype, branded type or validating constructor |
| "call init() first" | typestate, builder, or a constructor that inits |
| "keep in sync with X" | derive one from the other, or a test comparing them |
| "order matters" | a test that fails on reorder, or an explicit key |
| "only called from X", "don't use Y here" | visibility, or a lint rule (`no-restricted-imports`, clippy `disallowed_methods`) |
| "units are ms" | `timeoutMs`, `Duration`, a unit newtype |

Interactive session: propose the encoding and wait for approval. Unattended: encode only if the caller pre-approved encodings; otherwise delete and report the constraint as open.

**RESHAPE** (our code surprises the reader): fix the code instead. Rename it, extract a named function, or name the boolean. Mark the exact symbol and suggest the shape in one line.

**HOLD** (a foreign rule we cannot verify): the comment states a rule set by a dependency, platform, browser, vendor or protocol, and the docs or source were unreachable or left it unsettled. Keep it, mark it HOLD, and say where to check. This is the **only** case where doubt keeps a comment alive.

**SPARE** (it carries what code cannot):
- license headers
- a *why* forced by something we cannot change, confirmed at its source, with a link
- `// SAFETY:` on Rust `unsafe` (never kill it; only tighten it)
- public API doc comments that define a contract (params, errors, panics, examples)
- issue, RFC or spec links for constraints that code cannot express
- tool directives with a reason (`prettier-ignore`, `rustfmt::skip` on hand-aligned tables)

## Suppressions are comments too

For `eslint-disable`, `@ts-ignore`, `@ts-expect-error`, `#[allow]`, `noqa` and `nolint`, look up the rule first.
- The rule guards correctness or safety (floating promises, `no-unsafe-*`, `unwrap_used`, `unused_must_use`) → KILL the suppression and RESHAPE the code.
- The rule is style-only → SPARE, but only with a reason on the same line.
- `@ts-ignore` → always KILL. If a suppression is truly needed, use `@ts-expect-error` with a reason.
- A file-wide disable → KILL, then narrow it to the line.

## Evidence

- Read the surrounding code first. Never judge a comment by its text alone.
- `IMPORTANT`, `DO NOT REMOVE` and `careful` are signals to investigate, not proof. Trace the symbol. If the claim is about our code, the verdict is ENCODE or RESHAPE. If it is about a foreign rule, check the source: confirmed → SPARE, refuted → KILL citing the source, unreachable → HOLD.
- When in doubt about our own code, kill it. Never invent a reason for a comment to exist.

## Edge cases

| Situation | Verdict |
|---|---|
| Comment contradicts the code | KILL, and flag the code: one of the two is a bug |
| Workaround for a library bug | upstream issue open → SPARE with link; fixed → KILL the comment and flag the workaround code; not found → HOLD |
| Restating doc on a public item where docs are required (`deny(missing_docs)`) | RESHAPE into a real contract instead of killing |
| Regex or bit math | prefer a named constant or named groups; otherwise SPARE one line with an example match |
| Comment in a config file explaining a non-obvious value | SPARE; one that just names the key → KILL |
| Shell script usage header | SPARE (it is the CLI's contract) |
| Given/when/then markers in long tests | SPARE if used consistently across the project |

## Anti-patterns

- Shortening an alibi instead of killing it.
- Killing `SAFETY` comments or license headers.
- Replacing a comment with a worse name.
- The hunter editing code, or judging comments outside the scope.

## Output (hunter)

One theatrical opening line, then a plain table: `file:line | comment | verdict | reason / encoding / where to check`. Then the RESHAPE targets, the HOLD list, skipped files and counts, and one theatrical closing line.

**Done (executioner):** KILLs applied, approved ENCODEs implemented with a test proving the guard fires, RESHAPEs done or reported open, HOLDs reported, and the build and tests green.
