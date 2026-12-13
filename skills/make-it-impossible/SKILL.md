---
name: make-it-impossible
description: Fix a mistake at the architectural level so it cannot happen again, by climbing a ladder of guards (unrepresentable types, compiler checks, lint/tests/CI, action-time hooks, and docs only as a last resort), then proving the guard fires and fixing existing violations. Use after a bug, an agent mistake, a repeated review comment, or when a rule keeps being broken.
---

# Make It Impossible

A reminder is a wish. Structure is a guarantee. If a mistake happened once, assume it will happen again, by a person or by an agent.

## Principles

1. **Fix the class, not the instance.** Name the family of mistakes, not just this occurrence.
2. **Highest rung that fits.** The earlier a guard fires, the cheaper the mistake.
3. **Prove the guard bites.** Reintroduce the mistake and watch the guard catch it.
4. **Guards have error messages that teach.** The message says what is wrong and what to do instead.
5. **Docs are the last resort,** reserved for judgment calls a machine can't check.

## The ladder

| Rung | Mechanism | Examples |
|---|---|---|
| 1. Unrepresentable | types and schema | state enum instead of booleans; `NonEmptyVec`; `Money` newtype; DB `CHECK`/FK/`UNIQUE` |
| 2. Uncompilable | compiler and type checker | exhaustive `match`/`never`; branded IDs so `UserId` ≠ `OrderId`; `pub(crate)` visibility; `#[must_use]` |
| 3. Unmergeable | lint, test, CI check | custom ESLint rule, `no-restricted-imports`, clippy `disallowed_methods`, architecture test (module A may not import B), a test pinning the invariant |
| 4. Blocked at action time | hooks | Claude Code PreToolUse hook rejecting edits to Co-Chief's tests, a pre-commit hook blocking `.env`, a git hook on migrations |
| 5. Documented | CLAUDE.md, skills, README | only for judgment calls; say why no higher rung fits |

## Procedure

1. **Name the class:** "money computed with floats", "Chief editing test files", "handlers missing auth checks".
2. **Find the root:** why was the mistake possible at all? (`interrogate`)
3. **Choose the rung:** the highest one that can express the rule without huge cost. Note why the higher rungs don't fit.
4. **Implement the guard,** with a teaching error message.
5. **Prove it:** write the mistake again on purpose; the guard must stop it. Then remove the deliberate mistake.
6. **Sweep:** fix every existing violation the guard now flags, or add a time-boxed allowlist with a ticket.
7. **Log it** in `recipe-pls`: class, rung, guard location, proof.

## Hooks in this plugin

Action-time guards live in Hydro's `hooks/hooks.json`, with scripts referenced by `${CLAUDE_PLUGIN_ROOT}/...`. The arena guard (`scripts/hydro_arena.py guard`) is the reference example: it reads `agent_type` from the hook input to tell Co-Chief from Chief's side, blocks with exit code 2 and a teaching message, and is backed by a content-based PostToolUse watchdog (`watch`) that reverts any change the text check missed, so the guarantee does not depend on parsing commands. A hook script reads the tool call as JSON on stdin and exits non-zero with a message to block it. Keep hooks fast (< 1s), deterministic, and narrow in what they match.

## Specialized rules

- A guard that fires falsely gets fixed or removed fast; noisy guards get bypassed.
- Allowlists name each exception with a reason; never blanket-disable.
- Prefer one strong guard to three weak ones for the same rule.
- Agent mistakes deserve guards as much as human ones: hooks and tests don't get tired.
- For data rules, add both the DB constraint and the domain type; they protect different paths.

## Edge cases

| Situation | Do |
|---|---|
| Rule needs human judgment (naming quality, UX tone) | Rung 5 plus a review checklist item; say why |
| Language can't express the type (dynamic code) | Runtime validation at the boundary plus a test (rung 3) |
| Guard would slow CI a lot | Run it on changed files only, or nightly, and document the gap |
| Legacy code has 500 violations | Guard new code now (diff-only lint), and schedule a burn-down |
| Mistake came from a missing business rule | Add the rule first (`model-the-business`), then guard it |

## Done when

The mistake class is named, the guard is at the highest practical rung, the guard was seen failing on a deliberate violation, existing violations are fixed or tracked, and the decision is logged.
