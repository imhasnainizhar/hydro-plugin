---
name: make-it-impossible
description: Fix a mistake class at the architecture level with the highest-rung guard (types, compiler, lint, hook) so it cannot recur.
---

# Make it impossible

A reminder is a wish; structure is a guarantee. If a mistake happened once, a person or an agent will make it again.

## The ladder: pick the highest rung that fits

| Rung | Mechanism | Examples |
|---|---|---|
| 1 Unrepresentable | types, schema | a state enum instead of booleans, `NonEmptyVec`, a `Money` newtype, DB `CHECK`, FK, `UNIQUE` |
| 2 Uncompilable | compiler, type checker | exhaustive `match` or `never`, branded IDs, `pub(crate)`, `#[must_use]` |
| 3 Unmergeable | lint, test, CI | `no-restricted-imports`, clippy `disallowed_methods`, an architecture test, a test pinning the invariant |
| 4 Blocked at action time | hooks | a PreToolUse hook rejecting edits to Arbiter's tests, a pre-commit hook blocking `.env` |
| 5 Documented | CLAUDE.md, skill, README | only for judgment a machine cannot check; say why no higher rung fits |

## Steps

1. **Name the class**, not the instance: "money computed with floats", "handlers missing auth checks".
2. **Find why it was possible at all** (`interrogate`).
3. **Choose the rung** and note why each higher rung does not fit.
4. **Build the guard** with an error message that says what is wrong and what to do instead.
5. **Prove it bites:** commit the mistake on purpose, watch the guard stop it, remove it.
6. **Sweep** existing violations: fix them, or a time-boxed allowlist naming each exception.
7. **Log** class, rung, location, proof in `recipe-pls`.

## In scico mode

Not optional. Every mistake class a review catches (`critical`, `bug`, `risk`, `edge`, `major`) gets a guard after its fix. Captain provisions one scico-agent per class with the `guard` scicobook task. Prefer rung 3 in CI: a check that runs on every pull request outranks one that runs on one machine. A class only a human can judge is logged `review only` with the reason no higher rung fits. Nits and pre-existing findings are exempt.

## Guard rules

- A noisy guard gets bypassed: fix or remove false positives fast. One strong guard beats three weak ones.
- Never blanket-disable. Agents need guards as much as people: hooks and tests do not get tired.
- Data rules get both the DB constraint and the domain type; they protect different paths.
- A hook script reads the tool call as JSON on stdin and exits 2 with a message to block it. Keep it under a second, deterministic and narrow. `scripts/scico_arena.py guard` is the reference, backed by a content-based `watch` so the guarantee does not rest on parsing commands.

## Cases

| Situation | Do |
|---|---|
| Needs human judgment (naming, tone) | Rung 5 plus a review checklist line |
| Dynamic language cannot express the type | Boundary validation plus a test (rung 3) |
| Guard would slow CI badly | Changed files only, or nightly, and document the gap |
| 500 existing violations | Guard new code now (diff-only lint) and schedule a burn-down |
| The mistake came from a missing rule | Add the rule first (`rules-of-the-game`), then guard it |
