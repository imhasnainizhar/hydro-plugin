---
name: recipe-pls
description: Keep an append-only decision log with one row per decision (what, why, evidence, result), so a human can review long or unattended work and a later session can pick it up without re-deriving it. Defines what counts as a decision, the row format, the evidence standard, the review flags and the end-of-run summary. Use on long runs, autonomous work, Scico sessions, or when the user asks for an audit trail.
---

# Recipe, Please

A recipe lets someone else reproduce the dish. The log lets a human replay your reasoning, and lets the next session skip re-deciding.

## Principles

1. **Write when you decide,** not at the end. Memory rewrites history.
2. **Append-only.** Never edit or delete an old row; supersede it with a new row that references it.
3. **Evidence is concrete.** A command and its output, a `path:line`, a link, or a rule ID. "Seemed better" is not evidence.
4. **Flag what needs a human.** The log is a review queue, not a diary.

## Location

`scico/design-decisions.md` unless the project already has an ADR folder or the user names a path. One file per long-running effort is fine (`docs/decisions/<feature>.md`).

## Row format

```
| # | when (UTC) | decision | why | evidence | result | review |
|---|---|---|---|---|---|---|
| 12 | 2026-12-13 14:02 | Money as integer cents | BR-04 needs exact sums | float test lost 0.01 (test/money.test.ts:14) | GREEN | — |
| 13 | 2026-12-13 14:30 | ASSUMED refunds window is store-local time | user offline; safer default | BR-08 text silent on tz | pending | ⚑ confirm |
| 14 | 2026-12-13 15:10 | Supersedes #9: drop Redis cache | p95 fine without it (bench: 41ms) | bench/out.txt | GREEN | — |
```

`result`: `GREEN`, `RED`, `REVERTED`, `pending`. `review`: `⚑` plus what the human must check, or `—`.

## What counts as a decision

Log it if a reviewer could reasonably ask "why did you do that?":

- a design shape, a module boundary, a library or dependency added
- an assumption made because nobody could be asked (always `⚑`)
- deviating from the brief, the plan or a business rule
- a skipped step (tests not run, review not done) and the reason (always `⚑`)
- a rule added, changed or deferred
- a fix attempt that failed (the dead ends save the next person hours)
- a dispute between Chief and Co-Chief and how it was settled
- a destructive or hard-to-reverse action (migration, deletion, force operation) (always `⚑`)

Do not log routine edits, formatting, or choices dictated by an existing convention.

## Specialized rules

- **Failed attempts get rows too,** with `REVERTED` and what was learned.
- **Superseding:** a new row says `Supersedes #n`; the old row stays untouched.
- **Secrets never appear;** refer to them by name (`scico-secure-context-from-monster`).
- **Times in UTC,** absolute dates. Never "yesterday" or "earlier".
- **Link, don't paste.** Long outputs go to a file and the row links to it.
- **One decision per row.** Split compound decisions.

## End-of-run summary

Prepend or update at the top:

```
## Summary (as of 2026-12-13 18:00 UTC)
- Decisions: 23 (GREEN 18, REVERTED 3, pending 2)
- Needs human review (⚑): #13 refund timezone, #19 skipped load test
- Open: BR-11 DEFERRED by user
```

## Edge cases

| Situation | Do |
|---|---|
| Run interrupted mid-decision | Log it as `pending` immediately; the next session resolves it |
| Two agents logging at once | Only Chief writes the log; delegates report decisions to Chief |
| Decision reversed by the user | New row, `Supersedes #n`, reason: "user decision" with a quote |
| Log grows past ~200 rows | Start a new file and link the old one from the top |
| Decision with no evidence yet | Write it with `pending`, and fill the evidence in a later row |

## Done when

Every non-obvious choice has a row, every `⚑` is listed in the summary, and a stranger could explain the run's main decisions from the log alone.
