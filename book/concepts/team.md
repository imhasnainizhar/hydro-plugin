---
description: Chief, Co-Chief, scico-agents, reviewers and who may write what.
---

# The team

```
you
 │
Chief ── orchestrates and decides. Writes rules, scico/ and rules/. Writes no production code.
 ├─ Co-Chief ───────────── tests and benches (TDD), rule challenges, verdicts. One per session.
 ├─ scico-agent ×N ──────── the builders: every slice, stub, script, fix and branch sync
 ├─ scico-reviewer ──────── bugs, security, broken rules
 ├─ gray-hunter ─────────── judges comments
 ├─ scico-quality-reviewer ─ maintainability (optional)
 ├─ explorer ────────────── read-only search of code and web
 └─ consensus-reviewer ×2 ─ only under /scico-consensus
```

## Why Chief doesn't code

A main agent that also writes code fills its context with files and diffs, and its decisions and orchestration get worse. Chief holds goals, rules, decisions, briefs and reports. Builders hold the code. Chief reads *reports*, then verifies with `verify` and the test run, never trusting a report alone.

## Why Co-Chief is separate

Chief wants the code to work. Co-Chief wants proof it does what the business needs. It never sees Chief's implementation plan, only the rules and the interface contract, so its tests can't be shaped around the code.

## Who may write what

| | Chief | scico-agent | Co-Chief | Reviewers |
|---|---|---|---|---|
| Ledger, `scico/`, `rules/`, `state.md` | **W** | R | R | R |
| Production code | ✗ | **W** (own slice) | ✗ | R |
| Rule tests, benches, fixtures | ✗ | ✗ | **W** | R |

The ✗ cells are enforced by hooks, not by promises: see [the arena](arena.md).
