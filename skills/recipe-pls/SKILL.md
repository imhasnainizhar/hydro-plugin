---
name: recipe-pls
description: Keep an append-only decision log (what, why, evidence, result) on long or unattended runs.
---

# Recipe, please

The log lets a human replay your reasoning and the next session skip re-deciding. Write each row **when you decide**; memory rewrites history. Only Captain writes the log; delegates report decisions in their reports.

**Where:** the run log is `.scico/recipe.md`. A decision that shapes the design (a boundary, a dependency, a technology, a rule's mechanism) also gets its own file, `scico/decisions/D-<n>-<slug>.md`, with a `Status:` line, a `Rules:` line and the alternatives rejected (format in `technical-writing/references/project-docs.md`). A project with its own ADR folder or a path from the user keeps that instead. **Run log format:**

```
| # | when (UTC) | decision | why | evidence | result | review |
|---|---|---|---|---|---|---|
| 12 | 2026-12-13 14:02 | Money as integer cents | BR-04 needs exact sums | float test lost 0.01 (test/money.test.ts:14) | GREEN | — |
| 13 | 2026-12-13 14:30 | ASSUMED refund window is store-local | user away; safer default | BR-08 silent on tz | pending | ⚑ confirm |
| 14 | 2026-12-13 15:10 | Supersedes #9: drop Redis cache | p95 fine without it | bench/out.txt (41 ms) | GREEN | — |
```

`result`: `GREEN`, `RED`, `REVERTED`, `pending`. `review`: `⚑` plus what the human must check, or `—`.

## Log it if a reviewer could ask "why did you do that?"

| Always, with ⚑ | Also |
|---|---|
| an assumption made because nobody could be asked | a design shape, module boundary, added dependency |
| a skipped step and the reason | a deviation from the brief, plan or a rule |
| a destructive or hard-to-reverse action | a rule added, changed or deferred |
| | a failed attempt (`REVERTED`, with what it taught) |
| | a test-change request and how Arbiter ruled |

Not routine edits, formatting, or choices dictated by an existing convention.

## Rules

- **Append-only.** Supersede with a new row (`Supersedes #n`); never edit an old one. One decision per row.
- Evidence is a command and its output, a `path:line`, a link or a rule ID. "Seemed better" is not evidence. Long output goes to a file the row links to.
- Absolute UTC times. Never "earlier". No secrets: refer to them by name.
- Interrupted mid-decision: write it as `pending` now.
- A user reversal is a new row quoting the user. Past ~200 rows start a new file and link the old one.

**Top of the file, kept current:** `Summary (as of <UTC>): decisions N (GREEN a, REVERTED b, pending c) · needs review (⚑): #13, #19 · open: BR-11 DEFERRED`. Done when every non-obvious choice has a row and a stranger could explain the run from the log.
