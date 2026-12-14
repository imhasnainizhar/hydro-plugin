---
description: How the ledger, the scico/ folder and the rules/ folder keep decisions from fading.
---

# Project memory: ledger, `scico/` and `rules/`

Long design talks are where rules fade and where Co-Chief ends up testing the wrong thing. Scico keeps three layers so nothing lives only in the conversation.

| Layer | Where | Holds | Writer |
|---|---|---|---|
| **Ledger** | `.scico/rules.md` | every rule you state, **verbatim**, as `U-xx` rows | Chief |
| **`scico/`** | project root, committed | the decided truth, one small file per category | Chief |
| **`rules/`** | project root, committed | how code is written, one small file per category | Chief, with your yes |
| State | `.scico/state.md` and friends | phase, next steps, agent IDs, findings, the arena seal | Chief, hooks |

## The flow

```
you say it ─► ledger row (verbatim) ─► category file (precise, testable) ─► brief = pointers to both
```

## `scico/`

| File | Holds | IDs |
|---|---|---|
| `index.md` | map: files, revisions, current batch, open flags | |
| `business-rules.md` | what must be true | `BR` `BH` `NF` |
| `glossary.md` | one definition per domain word | |
| `data-model.md` | entities and constraints | `E` |
| `interface-contract.md` | signatures and errors for every observed entry point | `IF` |
| `design-decisions.md` | choices and rejected alternatives | `D` |
| `scope-and-constraints.md` | in/out of scope, deadlines, stack | `S` |
| `benchmarks.md` | performance budgets with a number, load and machine | `P` |
| `open-questions.md` | unknowns, with what is assumed meanwhile | `Q` |

Rules: one category per file; written the moment it is decided; briefs carry pointers, never prose; IDs are stable (a replaced row is struck through and points forward); each file has `Rev` that goes up on every edit so a reader knows when to re-read.

## `rules/`: coding rules, only when nothing else owns them

| Found in the project | Scico does |
|---|---|
| `CLAUDE.md` or `AGENTS.md` | follows it; never creates `rules/` |
| only `rules/index.md` | uses it |
| neither | recommends the setup **once**; builds it from your lint, formatter and CI config only after you say yes |

Files: `style.md`, `architecture.md`, `ci-checks.md`, `testing.md`, `errors-and-logging.md`, `security.md`, `dependencies.md`, `git-and-prs.md`, `lang-*.md`. Each rule is one line with an ID and what enforces it:

```
- R-ci-01  `pnpm lint && pnpm typecheck && pnpm test` must pass before any commit.   enforced by: CI
```

Agents read only the files their brief names: Co-Chief reads `testing.md` and `ci-checks.md`; a builder reads `style.md`, `architecture.md` and friends.

## After compaction

Hooks print the mode banner, the whole ledger and `scico/index.md`. Chief re-invokes `scico-mode`, which **resumes** and never restarts the interview.
