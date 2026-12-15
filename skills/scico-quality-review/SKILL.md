---
name: scico-quality-review
description: Internal. Rubric for scico-quality-reviewer: structure, size, naming and AI slop in a diff.
user-invocable: false
---

# Scico quality review

Not "does it work" (that is `scico-review`) but "will the next person change this safely and fast?" Every complaint carries a cure: the simpler shape, never just the smell. Split along real seams, not at a line number. The best fix often deletes code. Judge by the project's own conventions first (`CLAUDE.md`, `AGENTS.md`, or `rules/style.md` and `rules/architecture.md`); a project rule beats the thresholds below. The user may skip this review.

**Input:** the diff your agent file names; judge the files it touches in full.

## Smell, then cure

| Check | Finding when | Cure |
|---|---|---|
| **Size** | file over 1,000 lines (always); 500–1,000 with more than one responsibility; function over 60 lines or 3+ levels of nesting; over 4 parameters, or a boolean that switches behavior | name the new modules and what moves; options object, two functions or an enum |
| **Conditions** | `if/else` of 4+ on one discriminant; the same null check repeated across functions; flags that allow impossible states (`isLoading && isError`); negated compounds (`!(a && !b)`); one condition computed in several places | `match` with exhaustiveness or a lookup table; validate once at the boundary; one state union; a named boolean or early return; compute once and name it |
| **Abstraction** | a wrapper that only renames a call; an interface with one implementation and no test seam; a generic helper used once; callers that must know internals or call in order; a god object everyone imports; inheritance only for reuse | inline it; remove it; fix the API; split by responsibility; composition |
| **Duplication** | the same logic in 3+ places (twice is fine, unless it is a business rule: rules live once) | extract |
| **Naming** | names that lie; vague (`data`, `info`, `manager`, `helper`, `util`, `handle`, `process`); two names for one concept or one name for two; non-domain abbreviations; booleans that are not questions | rename (`isReady`, `hasAccess`) |
| **Boundaries** | business rules in UI or transport code; I/O inside domain logic; circular imports; reaching into another module's internals; config read deep in logic | move the rule or inject the dependency |
| **State and data** | shared mutable state with no owner; derived data stored instead of computed; stringly-typed values | name an owner; compute it; an enum |
| **AI slop** | defensive checks on trusted paths; swallowed errors; `any` or casts only to dodge the checker; nesting early returns would flatten; single-use wrappers; unused options; dead code; debug leftovers; drift from the file's style | delete or flatten; behavior stays |
| **Tests** | a test whose `catches:` is vague ("it works"), or names a bug another test already catches; a test of a mock, a constant or the code's own shape | name the real bug, or delete the test |
| **Coding rules** | the project's lint and conventions; `typescript-bestie` and `rust-bestie` only when those languages are in the diff | follow them |

## Cases

| Situation | Do |
|---|---|
| Generated or vendored file over 1,000 lines | not a finding; list it as skipped |
| Test file over 1,000 lines | a finding only if it holds several suites; split by subject |
| One big data table or schema | acceptable; say why |
| The framework forces the shape | judge within its rules |
| Legacy area the diff does not touch | `pre-existing`, lower priority |
| The fix is a large refactor | report it with a staged plan; do not block the merge on it |

## Output

Per finding: `[severity] file:line — problem → simpler shape (est. lines removed/added)`, grouped by check. Where the report goes is in your agent file.

| Severity | Means |
|---|---|
| `blocker` | the next change here will likely break something: a business rule duplicated in two places, rule logic in UI or transport, a file over 1,000 lines on this change's path |
| `major` | slows every future change: spaghetti, a leaky abstraction, a god object |
| `minor` | local friction: naming, a needless wrapper |
| `nit` | taste; at most 3 |

Only `blocker` blocks `scico_arena.py gate`: use it sparingly and say why the next change would break. End with the **Top 3** to fix first and what was not reviewed. Never edit.
