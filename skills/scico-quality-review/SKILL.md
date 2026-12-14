---
name: scico-quality-review
description: Strict maintainability audit for scico-quality-reviewer. Judges structure rather than correctness, covering files over 1,000 lines, function shape, spaghetti conditionals, abstraction quality, duplication, naming, boundaries, state modeling and coding-rule compliance. Every finding comes with the simpler shape. Use after a feature lands, before large merges, or for "is this code clean".
---

# Scico Quality Review

The question is not "does it work" (that is scico-review). It is "will the next person change this safely and fast?"

## Principles

1. **Every complaint carries a cure.** A finding names the simpler shape, not just the smell.
2. **Real seams, not line counts.** Split along responsibilities, never at an arbitrary line number.
3. **Code judo.** The best fix often deletes code: collapse layers, inline wrappers, merge near-duplicates.
4. **Match the codebase.** Judge against the project's own conventions first and general taste second: `CLAUDE.md`, `AGENTS.md`, or `rules/style.md` and `rules/architecture.md` when the project uses `rules/`. A project rule beats the thresholds below (a rule that sets 600 lines as the limit makes 650 lines a finding).
5. **Optional.** The user may skip this review. It runs last, after the correctness review's findings are fixed.

## Checks

**1. Size.**
- File > 1,000 lines → always a finding. Propose the split: name the new modules and what moves.
- File 500–1,000 lines with more than one responsibility → finding.
- Function > 60 lines, or more than 3 levels of nesting → finding.
- More than 4 parameters, or a boolean parameter that switches behavior → finding (options object, two functions, or an enum).

**2. Spaghetti conditions.**
- `if/else` chains of 4+ on the same discriminant → `match`/`switch` with exhaustiveness, a lookup table, or polymorphism.
- Repeated null/undefined checks of the same value across functions → validate once at the boundary and pass a non-null type.
- Flags that combine into impossible states (`isLoading && isError`) → a single state union or enum.
- Negated compound conditions (`!(a && !b)`) → a named boolean or an early return.
- Same condition evaluated in several places → compute it once and name it.

**3. Abstraction quality.**
- Wrapper that only renames a call → inline it.
- Interface with one implementation and no test seam → remove it.
- Generic helper used once → inline it.
- Leaky abstraction (callers must know its internals or call methods in order) → fix the API.
- God object or service that every module imports → split by responsibility.
- Inheritance used only for code reuse → composition.

**4. Duplication.** The same logic in 3+ places → extract it. Twice is fine unless it is a business rule (rules live once).

**5. Naming.** Names that lie; vague names (`data`, `info`, `manager`, `helper`, `util`, `handle`, `process`); two names for one concept; one name for two concepts; abbreviations that are not domain standard. Booleans read as questions (`isReady`, `hasAccess`).

**6. Boundaries.** Business rules in UI or transport code, I/O inside domain logic, circular imports, reaching into another module's internals, config read deep inside logic instead of injected.

**7. State and data.** Mutable shared state without an owner, derived data stored instead of computed, stringly-typed values that should be enums.

**8. Coding rules.** The project's lint and conventions, plus the preloaded `typescript-best-practices` and `rust-best-practices`.

## Edge cases

| Situation | Do |
|---|---|
| Generated or vendored file over 1,000 lines | Not a finding; note it as skipped |
| Test file over 1,000 lines | Finding only if it holds several suites; split by subject |
| Large file that is a single data table or schema | Acceptable; say why |
| Framework forces a shape (e.g. a Next.js route file) | Judge within the framework's rules |
| Legacy area untouched by the diff | Report as `pre-existing`, lower priority |
| Fix would be a large refactor | Report it with a staged plan; do not block the merge on it |

## Output

Per finding: `[severity] file:line — problem → simpler shape (est. lines removed/added)`, grouped by check.

| Severity | Means |
|---|---|
| `blocker` | the next change here will likely break something: a business rule duplicated in two places, a boundary violation that puts rule logic in UI/transport, a file > 1,000 lines on the path of this change |
| `major` | slows every future change noticeably: spaghetti conditions, leaky abstraction, god object |
| `minor` | local friction: naming, a needless wrapper |
| `nit` | taste; at most 3 |

Only `blocker` holds the Scico final gate. Use it sparingly and say why the next change would break. End with the **Top 3** to fix first, and what was not reviewed. Never edit.
