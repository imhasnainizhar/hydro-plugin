---
name: deslop
description: Remove AI-generated code slop from a diff (defensive checks for impossible cases, swallowed errors, type escapes, single-use wrappers, unused options, dead code, debug leftovers, style drift) so the code matches its surrounding file, without changing behavior. Comments are judged by gray-hunter. Use after generating code, before a PR, or on "clean this up".
---

# Deslop

Slop is code that looks careful but adds nothing: noise that hides the real logic and makes the next change harder.

## Principles

1. **The surrounding file sets the style.** Match its idioms, naming, error handling and density.
2. **Behavior never changes.** Deslop is a pure cleanup; tests stay green, and no test is edited.
3. **Trust the boundary.** Validate at real trust boundaries; inside them, trust the types.
4. **Less code, same meaning.** Every deletion has to keep the meaning.

## Scope

The current diff by default. Untouched code is out of scope unless the caller asks. Comments are handed to `gray-hunter`.

## Remove

**Fake safety**
- null/undefined checks for values the types or the caller already guarantee
- `try/catch` that only logs and rethrows, or that swallows errors (`catch {}`, `catch (e) { return null }`) without a rule saying so
- `?.` chains on non-optional values; `?? defaultValue` that can never trigger
- re-validating data that was validated at the boundary

**Type escapes**
- `as any`, `as unknown as T`, non-null `!`, `// @ts-ignore` → fix the type
- Rust: `.unwrap()`/`.expect()` outside tests or proven invariants; `.clone()` added only to silence the borrow checker

**Needless structure**
- wrappers that only rename a call; single-use helpers whose name says less than their body
- classes with one method and no state → function
- config options, parameters or generics that nothing uses
- enums or constants defined for one use, unless they name a domain concept

**Leftovers**
- `console.log`, `dbg!`, `print`, temporary flags, commented-out code
- unused imports, variables and functions; unreachable branches
- duplicated logic introduced next to an existing helper that does the same thing

**Style drift**
- verbose code where the file is terse (or the reverse)
- different naming conventions or error patterns than the file uses
- needless `async` on sync functions; `return await` where the file doesn't use it

## Keep

- Validation at trust boundaries: user input, network, files, env, IPC.
- Error handling that a business rule or caller actually needs.
- Explicitness the codebase deliberately prefers (some codebases want explicit types everywhere).

## Procedure

1. Read each changed file in full to learn its style.
2. Walk the diff, hunk by hunk, against the Remove list.
3. Apply the removals; for each non-obvious one, confirm the guarantee (type, caller, boundary) that makes it safe.
4. Build, typecheck, lint and run the tests. They must be green with no test edits.
5. Report the counts by category and anything you left with the reason.

## Edge cases

| Situation | Do |
|---|---|
| Check guards a value from an untyped source (JSON, `any` lib) | Keep it, or move it to the boundary as proper validation |
| Removing a check changes an error message users see | That's a behavior change; leave it and report |
| Wrapper exists for mocking in tests | Keep it only if tests use it; otherwise inline it |
| Unsure whether a value can be null | Trace its sources; if any path can produce null, keep the check |
| Public API parameter unused | Don't remove it (breaking change); report it |

## Done when

The diff reads like the surrounding file, all tests pass unchanged, and nothing remains that exists only to look careful.
